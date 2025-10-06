# Copyright 2024 B.M.
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from flask import Blueprint, jsonify, request, url_for
from src.models.subscription import Subscription, Payment, db
from src.models.user import User
from src.services.skrill_service import SkrillService
from datetime import datetime
import uuid
import logging

logger = logging.getLogger(__name__)
payment_bp = Blueprint('payment', __name__)
skrill_service = SkrillService()

@payment_bp.route('/payment/create-session', methods=['POST'])
def create_payment_session():
    """Create a payment session with Skrill."""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['user_id', 'plan_type', 'billing_cycle']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Get user information
        user = User.query.get(data['user_id'])
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get pricing information
        from src.routes.subscription import PRICING_PLANS
        plan_type = data['plan_type']
        billing_cycle = data['billing_cycle']
        
        if plan_type not in PRICING_PLANS or billing_cycle not in PRICING_PLANS[plan_type]:
            return jsonify({'error': 'Invalid plan or billing cycle'}), 400
        
        amount = PRICING_PLANS[plan_type][billing_cycle]
        
        # Skip payment processing for freemium plans
        if amount == 0:
            return jsonify({
                'success': True,
                'payment_required': False,
                'message': 'No payment required for freemium plan'
            })
        
        # Generate unique transaction ID
        transaction_id = f"sg_{uuid.uuid4().hex[:16]}"
        
        # Create payment record
        payment = Payment(
            subscription_id=None,  # Will be set after subscription creation
            user_id=data['user_id'],
            amount=amount,
            currency=data.get('currency', 'GBP'),
            status='pending',
            payment_gateway='skrill',
            gateway_transaction_id=transaction_id
        )
        
        db.session.add(payment)
        db.session.commit()
        
        # Prepare payment data for Skrill
        base_url = request.host_url.rstrip('/')
        payment_data = {
            'amount': str(amount),
            'currency': data.get('currency', 'GBP'),
            'detail1_description': f'ShadowGuard {plan_type.title()} Plan',
            'detail1_text': f'{billing_cycle.title()} subscription to ShadowGuard Enterprise AI Security',
            'return_url': f"{base_url}/payment/success?payment_id={payment.id}",
            'cancel_url': f"{base_url}/payment/cancel?payment_id={payment.id}",
            'status_url': f"{base_url}/api/webhooks/skrill",
            'customer_email': user.email,
            'transaction_id': transaction_id
        }
        
        # Create Skrill payment session
        skrill_result = skrill_service.create_payment_session(payment_data)
        
        if not skrill_result['success']:
            # Update payment status to failed
            payment.status = 'failed'
            payment.failure_reason = skrill_result.get('error', 'Unknown error')
            db.session.commit()
            
            return jsonify({
                'success': False,
                'error': 'Failed to create payment session',
                'details': skrill_result.get('error')
            }), 500
        
        # Update payment with Skrill session information
        payment.gateway_payment_id = skrill_result['session_id']
        db.session.commit()
        
        logger.info(f"Payment session created for user {data['user_id']}: {transaction_id}")
        
        return jsonify({
            'success': True,
            'payment_required': True,
            'payment_id': payment.id,
            'payment_url': skrill_result['payment_url'],
            'session_id': skrill_result['session_id'],
            'transaction_id': transaction_id,
            'amount': amount,
            'currency': data.get('currency', 'GBP')
        })
        
    except Exception as e:
        logger.error(f"Error creating payment session: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500

@payment_bp.route('/payment/success')
def payment_success():
    """Handle successful payment return from Skrill."""
    payment_id = request.args.get('payment_id')
    
    if not payment_id:
        return "Payment ID missing", 400
    
    payment = Payment.query.get(payment_id)
    if not payment:
        return "Payment not found", 404
    
    # The actual payment status will be updated via webhook
    # This is just a user-facing success page
    return f"""
    <html>
    <head><title>Payment Successful - ShadowGuard</title></head>
    <body>
        <h1>Payment Successful!</h1>
        <p>Thank you for your payment. Your ShadowGuard subscription is being processed.</p>
        <p>Transaction ID: {payment.gateway_transaction_id}</p>
        <p>You will receive a confirmation email shortly.</p>
        <a href="/">Return to Dashboard</a>
    </body>
    </html>
    """

@payment_bp.route('/payment/cancel')
def payment_cancel():
    """Handle cancelled payment return from Skrill."""
    payment_id = request.args.get('payment_id')
    
    if payment_id:
        payment = Payment.query.get(payment_id)
        if payment and payment.status == 'pending':
            payment.status = 'cancelled'
            db.session.commit()
    
    return f"""
    <html>
    <head><title>Payment Cancelled - ShadowGuard</title></head>
    <body>
        <h1>Payment Cancelled</h1>
        <p>Your payment has been cancelled. No charges have been made.</p>
        <p>You can try again or contact support if you need assistance.</p>
        <a href="/">Return to Dashboard</a>
    </body>
    </html>
    """

@payment_bp.route('/payment/status/<int:payment_id>', methods=['GET'])
def get_payment_status(payment_id):
    """Get the status of a payment."""
    payment = Payment.query.get_or_404(payment_id)
    
    return jsonify({
        'payment_id': payment.id,
        'status': payment.status,
        'amount': float(payment.amount) if payment.amount else None,
        'currency': payment.currency,
        'gateway_transaction_id': payment.gateway_transaction_id,
        'created_at': payment.created_at.isoformat() if payment.created_at else None,
        'updated_at': payment.updated_at.isoformat() if payment.updated_at else None
    })

@payment_bp.route('/payment/refund', methods=['POST'])
def initiate_refund():
    """Initiate a refund for a payment."""
    try:
        data = request.json
        
        # Validate required fields
        if 'payment_id' not in data:
            return jsonify({'error': 'Missing payment_id'}), 400
        
        payment = Payment.query.get(data['payment_id'])
        if not payment:
            return jsonify({'error': 'Payment not found'}), 404
        
        if payment.status != 'completed':
            return jsonify({'error': 'Can only refund completed payments'}), 400
        
        if not payment.gateway_payment_id:
            return jsonify({'error': 'Missing gateway payment ID'}), 400
        
        # Prepare refund data
        refund_data = {
            'mb_transaction_id': payment.gateway_payment_id,
            'note': data.get('reason', 'Refund requested by customer')
        }
        
        # Add amount for partial refunds
        if 'amount' in data:
            refund_data['amount'] = data['amount']
        
        # Initiate refund with Skrill
        skrill_result = skrill_service.initiate_refund(refund_data)
        
        if not skrill_result['success']:
            return jsonify({
                'success': False,
                'error': 'Failed to initiate refund',
                'details': skrill_result.get('error')
            }), 500
        
        # Update payment status
        payment.status = 'refunded'
        payment.refund_reason = data.get('reason', 'Refund requested by customer')
        payment.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Refund initiated for payment {payment.id}")
        
        return jsonify({
            'success': True,
            'refund_session_id': skrill_result['refund_session_id'],
            'message': 'Refund initiated successfully'
        })
        
    except Exception as e:
        logger.error(f"Error initiating refund: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500


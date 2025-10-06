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

from flask import Blueprint, jsonify, request
from src.models.subscription import Subscription, Payment, db
from datetime import datetime
import os
import hashlib
import hmac

subscription_bp = Blueprint('subscription', __name__)

# Pricing configuration
PRICING_PLANS = {
    'freemium': {'monthly': 0, 'quarterly': 0, 'half_yearly': 0, 'annual': 0},
    'essential': {'monthly': 2, 'quarterly': 5.10, 'half_yearly': 9, 'annual': 14.40},
    'professional': {'monthly': 3.50, 'quarterly': 8.93, 'half_yearly': 15.75, 'annual': 25.20},
    'enterprise': {'monthly': 5, 'quarterly': 12.75, 'half_yearly': 22.50, 'annual': 36}
}

@subscription_bp.route('/plans', methods=['GET'])
def get_pricing_plans():
    """Get available pricing plans."""
    return jsonify(PRICING_PLANS)

@subscription_bp.route('/subscriptions', methods=['GET'])
def get_subscriptions():
    """Get subscriptions with optional filtering."""
    user_id = request.args.get('user_id')
    status = request.args.get('status')
    
    query = Subscription.query
    
    if user_id:
        query = query.filter(Subscription.user_id == user_id)
    if status:
        query = query.filter(Subscription.status == status)
    
    subscriptions = query.all()
    return jsonify([subscription.to_dict() for subscription in subscriptions])

@subscription_bp.route('/subscriptions', methods=['POST'])
def create_subscription():
    """Create a new subscription."""
    data = request.json
    
    # Validate required fields
    required_fields = ['user_id', 'plan_type', 'billing_cycle']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Validate plan and billing cycle
    plan_type = data['plan_type']
    billing_cycle = data['billing_cycle']
    
    if plan_type not in PRICING_PLANS:
        return jsonify({'error': 'Invalid plan type'}), 400
    
    if billing_cycle not in PRICING_PLANS[plan_type]:
        return jsonify({'error': 'Invalid billing cycle'}), 400
    
    # Get the amount from pricing configuration
    amount = PRICING_PLANS[plan_type][billing_cycle]
    
    subscription = Subscription(
        user_id=data['user_id'],
        plan_type=plan_type,
        billing_cycle=billing_cycle,
        amount=amount,
        currency=data.get('currency', 'GBP'),
        payment_gateway=data.get('payment_gateway', 'skrill')
    )
    
    # Calculate next billing date
    subscription.next_billing_date = subscription.calculate_next_billing_date()
    
    try:
        db.session.add(subscription)
        db.session.commit()
        return jsonify(subscription.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create subscription'}), 500

@subscription_bp.route('/subscriptions/<int:subscription_id>', methods=['GET'])
def get_subscription(subscription_id):
    """Get a specific subscription by ID."""
    subscription = Subscription.query.get_or_404(subscription_id)
    return jsonify(subscription.to_dict())

@subscription_bp.route('/subscriptions/<int:subscription_id>', methods=['PUT'])
def update_subscription(subscription_id):
    """Update an existing subscription."""
    subscription = Subscription.query.get_or_404(subscription_id)
    data = request.json
    
    # Update fields if provided
    if 'plan_type' in data and 'billing_cycle' in data:
        plan_type = data['plan_type']
        billing_cycle = data['billing_cycle']
        
        if plan_type in PRICING_PLANS and billing_cycle in PRICING_PLANS[plan_type]:
            subscription.plan_type = plan_type
            subscription.billing_cycle = billing_cycle
            subscription.amount = PRICING_PLANS[plan_type][billing_cycle]
    
    if 'status' in data:
        subscription.status = data['status']
    
    if 'gateway_subscription_id' in data:
        subscription.gateway_subscription_id = data['gateway_subscription_id']
    
    subscription.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify(subscription.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update subscription'}), 500

@subscription_bp.route('/subscriptions/<int:subscription_id>/cancel', methods=['POST'])
def cancel_subscription(subscription_id):
    """Cancel a subscription."""
    subscription = Subscription.query.get_or_404(subscription_id)
    
    subscription.status = 'cancelled'
    subscription.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify({'message': 'Subscription cancelled successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to cancel subscription'}), 500

@subscription_bp.route('/payments', methods=['GET'])
def get_payments():
    """Get payments with optional filtering."""
    user_id = request.args.get('user_id')
    subscription_id = request.args.get('subscription_id')
    status = request.args.get('status')
    limit = request.args.get('limit', 100, type=int)
    
    query = Payment.query
    
    if user_id:
        query = query.filter(Payment.user_id == user_id)
    if subscription_id:
        query = query.filter(Payment.subscription_id == subscription_id)
    if status:
        query = query.filter(Payment.status == status)
    
    # Order by transaction date descending and limit results
    payments = query.order_by(Payment.transaction_date.desc()).limit(limit).all()
    
    return jsonify([payment.to_dict() for payment in payments])

@subscription_bp.route('/payments', methods=['POST'])
def create_payment():
    """Create a new payment record."""
    data = request.json
    
    # Validate required fields
    required_fields = ['subscription_id', 'user_id', 'amount', 'status', 'payment_gateway']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    payment = Payment(
        subscription_id=data['subscription_id'],
        user_id=data['user_id'],
        amount=data['amount'],
        currency=data.get('currency', 'GBP'),
        status=data['status'],
        payment_method=data.get('payment_method'),
        payment_gateway=data['payment_gateway'],
        gateway_transaction_id=data.get('gateway_transaction_id'),
        gateway_payment_id=data.get('gateway_payment_id'),
        failure_reason=data.get('failure_reason'),
        refund_reason=data.get('refund_reason')
    )
    
    try:
        db.session.add(payment)
        db.session.commit()
        return jsonify(payment.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create payment record'}), 500

@subscription_bp.route('/payments/<int:payment_id>', methods=['PUT'])
def update_payment(payment_id):
    """Update a payment record (typically for status updates)."""
    payment = Payment.query.get_or_404(payment_id)
    data = request.json
    
    # Update fields if provided
    if 'status' in data:
        payment.status = data['status']
    if 'gateway_transaction_id' in data:
        payment.gateway_transaction_id = data['gateway_transaction_id']
    if 'gateway_payment_id' in data:
        payment.gateway_payment_id = data['gateway_payment_id']
    if 'failure_reason' in data:
        payment.failure_reason = data['failure_reason']
    if 'refund_reason' in data:
        payment.refund_reason = data['refund_reason']
    
    payment.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        return jsonify(payment.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update payment'}), 500

@subscription_bp.route('/webhooks/skrill', methods=['POST'])
def skrill_webhook():
    """Handle Skrill webhook notifications."""
    try:
        # Import here to avoid circular imports
        from src.services.skrill_service import SkrillService
        skrill_service = SkrillService()
        
        # Get the form data (Skrill sends form-encoded data)
        post_data = request.form.to_dict()
        
        # Process the webhook
        webhook_result = skrill_service.process_webhook_notification(post_data)
        
        if not webhook_result['success']:
            logger.error(f"Skrill webhook processing failed: {webhook_result.get('error')}")
            return jsonify({'error': 'Webhook processing failed'}), 400
        
        event_type = webhook_result['event_type']
        webhook_data = webhook_result['data']
        
        # Find the payment record
        transaction_id = webhook_data.get('transaction_id')
        payment = Payment.query.filter_by(gateway_transaction_id=transaction_id).first()
        
        if not payment:
            logger.warning(f"Payment not found for transaction ID: {transaction_id}")
            return jsonify({'status': 'payment_not_found'}), 200
        
        # Update payment status based on event type
        if event_type == 'payment_completed':
            payment.status = 'completed'
            payment.gateway_payment_id = webhook_data.get('mb_transaction_id')
            
            # Create or update subscription if payment is completed
            if payment.subscription_id is None:
                # Create new subscription
                subscription = Subscription(
                    user_id=payment.user_id,
                    plan_type='professional',  # Default, should be determined from payment context
                    billing_cycle='monthly',   # Default, should be determined from payment context
                    amount=payment.amount,
                    currency=payment.currency,
                    status='active',
                    payment_gateway='skrill',
                    gateway_subscription_id=webhook_data.get('mb_transaction_id')
                )
                subscription.next_billing_date = subscription.calculate_next_billing_date()
                
                db.session.add(subscription)
                db.session.flush()  # Get the subscription ID
                
                payment.subscription_id = subscription.id
            else:
                # Update existing subscription
                subscription = Subscription.query.get(payment.subscription_id)
                if subscription:
                    subscription.status = 'active'
                    subscription.updated_at = datetime.utcnow()
        
        elif event_type == 'payment_failed':
            payment.status = 'failed'
            payment.failure_reason = 'Payment failed at gateway'
        
        elif event_type == 'payment_cancelled':
            payment.status = 'cancelled'
        
        elif event_type == 'payment_chargeback':
            payment.status = 'refunded'
            payment.refund_reason = 'Chargeback'
            
            # Suspend subscription if exists
            if payment.subscription_id:
                subscription = Subscription.query.get(payment.subscription_id)
                if subscription:
                    subscription.status = 'suspended'
                    subscription.updated_at = datetime.utcnow()
        
        payment.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Processed Skrill webhook: {event_type} for payment {payment.id}")
        
        return jsonify({'status': 'success'}), 200
        
    except Exception as e:
        logger.error(f"Error processing Skrill webhook: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Internal server error'}), 500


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

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
from decimal import Decimal
from src.models.user import db

class Subscription(db.Model):
    """Model for user subscriptions and billing."""
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    plan_type = db.Column(db.String(50), nullable=False)  # 'freemium', 'essential', 'professional', 'enterprise'
    status = db.Column(db.String(20), default='active')  # 'active', 'cancelled', 'expired', 'suspended'
    billing_cycle = db.Column(db.String(20), default='monthly')  # 'monthly', 'quarterly', 'half_yearly', 'annual'
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), default='GBP')
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    end_date = db.Column(db.DateTime)
    next_billing_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Payment gateway information
    payment_gateway = db.Column(db.String(50))  # 'skrill', 'stripe', 'paypal'
    gateway_subscription_id = db.Column(db.String(200))  # External subscription ID
    
    def __repr__(self):
        return f'<Subscription {self.plan_type} for user {self.user_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'plan_type': self.plan_type,
            'status': self.status,
            'billing_cycle': self.billing_cycle,
            'amount': float(self.amount) if self.amount else None,
            'currency': self.currency,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'next_billing_date': self.next_billing_date.isoformat() if self.next_billing_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'payment_gateway': self.payment_gateway,
            'gateway_subscription_id': self.gateway_subscription_id
        }
    
    def calculate_next_billing_date(self):
        """Calculate the next billing date based on billing cycle."""
        if not self.start_date:
            return None
            
        if self.billing_cycle == 'monthly':
            return self.start_date + timedelta(days=30)
        elif self.billing_cycle == 'quarterly':
            return self.start_date + timedelta(days=90)
        elif self.billing_cycle == 'half_yearly':
            return self.start_date + timedelta(days=180)
        elif self.billing_cycle == 'annual':
            return self.start_date + timedelta(days=365)
        else:
            return self.start_date + timedelta(days=30)  # Default to monthly

class Payment(db.Model):
    """Model for payment transactions."""
    
    id = db.Column(db.Integer, primary_key=True)
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscription.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), default='GBP')
    status = db.Column(db.String(20), nullable=False)  # 'pending', 'completed', 'failed', 'refunded'
    payment_method = db.Column(db.String(50))  # 'credit_card', 'debit_card', 'bank_transfer', 'digital_wallet'
    payment_gateway = db.Column(db.String(50), nullable=False)  # 'skrill', 'stripe', 'paypal'
    gateway_transaction_id = db.Column(db.String(200))  # External transaction ID
    gateway_payment_id = db.Column(db.String(200))  # External payment ID
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Additional metadata
    failure_reason = db.Column(db.Text)  # Reason for failed payments
    refund_reason = db.Column(db.Text)  # Reason for refunds
    
    def __repr__(self):
        return f'<Payment {self.amount} {self.currency} - {self.status}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'subscription_id': self.subscription_id,
            'user_id': self.user_id,
            'amount': float(self.amount) if self.amount else None,
            'currency': self.currency,
            'status': self.status,
            'payment_method': self.payment_method,
            'payment_gateway': self.payment_gateway,
            'gateway_transaction_id': self.gateway_transaction_id,
            'gateway_payment_id': self.gateway_payment_id,
            'transaction_date': self.transaction_date.isoformat() if self.transaction_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'failure_reason': self.failure_reason,
            'refund_reason': self.refund_reason
        }


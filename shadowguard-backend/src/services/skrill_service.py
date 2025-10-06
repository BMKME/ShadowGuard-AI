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

import os
import requests
import hashlib
import hmac
import logging
from typing import Dict, Optional, Any
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

class SkrillService:
    """Service for handling Skrill payment gateway integration."""
    
    def __init__(self):
        self.merchant_email = os.environ.get('SKRILL_MERCHANT_EMAIL')
        self.merchant_id = os.environ.get('SKRILL_MERCHANT_ID')
        self.api_password = os.environ.get('SKRILL_API_PASSWORD')
        self.secret_word = os.environ.get('SKRILL_SECRET_WORD')
        self.base_url = os.environ.get('SKRILL_BASE_URL', 'https://www.skrill.com')
        self.mqi_url = f"{self.base_url}/app/payment.pl"
        self.refund_url = f"{self.base_url}/app/refund.pl"
        
        if not all([self.merchant_email, self.api_password]):
            logger.warning("Skrill credentials not fully configured. Some features may not work.")
    
    def create_payment_session(self, payment_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a Skrill payment session.
        
        Args:
            payment_data: Dictionary containing payment information
                - amount: Payment amount
                - currency: Currency code (e.g., 'GBP', 'USD')
                - detail1_description: Description of the payment
                - detail1_text: Additional details
                - return_url: URL to redirect after successful payment
                - cancel_url: URL to redirect if payment is cancelled
                - status_url: URL for webhook notifications
                - customer_email: Customer's email address
                - transaction_id: Unique transaction identifier
        
        Returns:
            Dictionary containing session_id and payment_url or error information
        """
        try:
            # Prepare the payment request data
            request_data = {
                'pay_to_email': self.merchant_email,
                'amount': payment_data['amount'],
                'currency': payment_data['currency'],
                'detail1_description': payment_data.get('detail1_description', 'ShadowGuard Subscription'),
                'detail1_text': payment_data.get('detail1_text', 'Enterprise AI Security Platform'),
                'return_url': payment_data['return_url'],
                'cancel_url': payment_data['cancel_url'],
                'status_url': payment_data['status_url'],
                'language': payment_data.get('language', 'EN'),
                'customer_email': payment_data['customer_email'],
                'transaction_id': payment_data['transaction_id'],
                'payment_methods': 'WLT,ACC,VSA,MSC,VSD,SLO,AMX,PSP,GCB,DNK,PSC,NTL,CSI,OBT,GIR,DID,SFT,ENT,EBT,SO2,IDL,PLI,PWY,EPY,GLU,ALI,PMI',
                'logo_url': payment_data.get('logo_url', ''),
                'prepare_only': '1'  # This creates a session without redirecting
            }
            
            # Add merchant ID if available
            if self.merchant_id:
                request_data['merchant_id'] = self.merchant_id
            
            # Make the request to Skrill
            response = requests.post(self.mqi_url, data=request_data, timeout=30)
            response.raise_for_status()
            
            # Parse the response
            response_text = response.text.strip()
            
            if response_text.startswith('ERROR'):
                logger.error(f"Skrill payment session creation failed: {response_text}")
                return {
                    'success': False,
                    'error': response_text,
                    'error_code': 'SKRILL_SESSION_ERROR'
                }
            
            # The response should be a session ID
            session_id = response_text
            payment_url = f"{self.base_url}/app/payment.pl?sid={session_id}"
            
            logger.info(f"Skrill payment session created successfully: {session_id}")
            
            return {
                'success': True,
                'session_id': session_id,
                'payment_url': payment_url
            }
            
        except requests.RequestException as e:
            logger.error(f"Network error creating Skrill payment session: {str(e)}")
            return {
                'success': False,
                'error': f"Network error: {str(e)}",
                'error_code': 'NETWORK_ERROR'
            }
        except Exception as e:
            logger.error(f"Unexpected error creating Skrill payment session: {str(e)}")
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'error_code': 'UNEXPECTED_ERROR'
            }
    
    def verify_webhook_signature(self, post_data: Dict[str, Any]) -> bool:
        """
        Verify the authenticity of a Skrill webhook notification.
        
        Args:
            post_data: The POST data received from Skrill webhook
            
        Returns:
            True if the signature is valid, False otherwise
        """
        if not self.secret_word:
            logger.warning("Skrill secret word not configured. Cannot verify webhook signature.")
            return False
        
        try:
            # Extract required fields for signature verification
            merchant_id = post_data.get('merchant_id', '')
            transaction_id = post_data.get('transaction_id', '')
            secret_word = self.secret_word
            mb_amount = post_data.get('mb_amount', '')
            mb_currency = post_data.get('mb_currency', '')
            status = post_data.get('status', '')
            
            # Create the signature string
            signature_string = f"{merchant_id}{transaction_id}{secret_word}{mb_amount}{mb_currency}{status}"
            
            # Calculate MD5 hash
            calculated_signature = hashlib.md5(signature_string.encode('utf-8')).hexdigest().upper()
            
            # Get the signature from the POST data
            received_signature = post_data.get('md5sig', '').upper()
            
            # Compare signatures
            is_valid = calculated_signature == received_signature
            
            if not is_valid:
                logger.warning(f"Invalid Skrill webhook signature. Expected: {calculated_signature}, Received: {received_signature}")
            
            return is_valid
            
        except Exception as e:
            logger.error(f"Error verifying Skrill webhook signature: {str(e)}")
            return False
    
    def process_webhook_notification(self, post_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process a Skrill webhook notification.
        
        Args:
            post_data: The POST data received from Skrill webhook
            
        Returns:
            Dictionary containing processed webhook information
        """
        try:
            # Verify the webhook signature
            if not self.verify_webhook_signature(post_data):
                return {
                    'success': False,
                    'error': 'Invalid webhook signature',
                    'error_code': 'INVALID_SIGNATURE'
                }
            
            # Extract webhook data
            webhook_data = {
                'transaction_id': post_data.get('transaction_id'),
                'mb_transaction_id': post_data.get('mb_transaction_id'),
                'status': post_data.get('status'),
                'amount': post_data.get('mb_amount'),
                'currency': post_data.get('mb_currency'),
                'customer_email': post_data.get('pay_from_email'),
                'payment_type': post_data.get('payment_type'),
                'merchant_id': post_data.get('merchant_id'),
                'timestamp': post_data.get('timestamp')
            }
            
            # Determine the event type based on status
            status = int(post_data.get('status', -1))
            
            if status == 2:
                event_type = 'payment_completed'
            elif status == 0:
                event_type = 'payment_pending'
            elif status == -1:
                event_type = 'payment_cancelled'
            elif status == -2:
                event_type = 'payment_failed'
            elif status == -3:
                event_type = 'payment_chargeback'
            else:
                event_type = 'payment_unknown'
            
            webhook_data['event_type'] = event_type
            
            logger.info(f"Processed Skrill webhook: {event_type} for transaction {webhook_data['transaction_id']}")
            
            return {
                'success': True,
                'event_type': event_type,
                'data': webhook_data
            }
            
        except Exception as e:
            logger.error(f"Error processing Skrill webhook: {str(e)}")
            return {
                'success': False,
                'error': f"Processing error: {str(e)}",
                'error_code': 'PROCESSING_ERROR'
            }
    
    def initiate_refund(self, refund_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Initiate a refund through Skrill.
        
        Args:
            refund_data: Dictionary containing refund information
                - mb_transaction_id: Skrill transaction ID to refund
                - amount: Refund amount (optional, defaults to full amount)
                - note: Refund note/reason
        
        Returns:
            Dictionary containing refund result
        """
        if not self.api_password:
            return {
                'success': False,
                'error': 'Skrill API password not configured',
                'error_code': 'MISSING_CREDENTIALS'
            }
        
        try:
            request_data = {
                'action': 'prepare',
                'email': self.merchant_email,
                'password': self.api_password,
                'transaction_id': refund_data['mb_transaction_id'],
                'refund_note': refund_data.get('note', 'Refund processed by ShadowGuard')
            }
            
            # Add amount if specified (partial refund)
            if 'amount' in refund_data:
                request_data['amount'] = refund_data['amount']
            
            response = requests.post(self.refund_url, data=request_data, timeout=30)
            response.raise_for_status()
            
            response_text = response.text.strip()
            
            if response_text.startswith('ERROR'):
                logger.error(f"Skrill refund failed: {response_text}")
                return {
                    'success': False,
                    'error': response_text,
                    'error_code': 'SKRILL_REFUND_ERROR'
                }
            
            # The response should be a refund session ID
            refund_session_id = response_text
            
            logger.info(f"Skrill refund initiated successfully: {refund_session_id}")
            
            return {
                'success': True,
                'refund_session_id': refund_session_id
            }
            
        except requests.RequestException as e:
            logger.error(f"Network error initiating Skrill refund: {str(e)}")
            return {
                'success': False,
                'error': f"Network error: {str(e)}",
                'error_code': 'NETWORK_ERROR'
            }
        except Exception as e:
            logger.error(f"Unexpected error initiating Skrill refund: {str(e)}")
            return {
                'success': False,
                'error': f"Unexpected error: {str(e)}",
                'error_code': 'UNEXPECTED_ERROR'
            }
    
    def get_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        """
        Get the status of a Skrill transaction.
        
        Args:
            transaction_id: The Skrill transaction ID
            
        Returns:
            Dictionary containing transaction status information
        """
        # Note: This would require Skrill's MQI (Merchant Query Interface) API
        # which may require additional setup and credentials
        logger.info(f"Transaction status check requested for: {transaction_id}")
        
        return {
            'success': False,
            'error': 'Transaction status checking not implemented',
            'error_code': 'NOT_IMPLEMENTED'
        }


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
from datetime import datetime
from src.models.user import db

class Policy(db.Model):
    """Model for AI governance policies and guardrails."""
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    policy_type = db.Column(db.String(50), nullable=False)  # 'data_protection', 'compliance', 'custom'
    rules = db.Column(db.JSON, nullable=False)  # JSON structure containing policy rules
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    def __repr__(self):
        return f'<Policy {self.name}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'policy_type': self.policy_type,
            'rules': self.rules,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'created_by': self.created_by
        }

class AuditLog(db.Model):
    """Model for immutable audit logs."""
    
    id = db.Column(db.Integer, primary_key=True)
    event_type = db.Column(db.String(100), nullable=False)  # 'policy_violation', 'data_redaction', 'access_denied'
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    policy_id = db.Column(db.Integer, db.ForeignKey('policy.id'))
    event_data = db.Column(db.JSON)  # JSON structure containing event details
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    source_ip = db.Column(db.String(45))  # IPv4 or IPv6
    user_agent = db.Column(db.Text)
    
    def __repr__(self):
        return f'<AuditLog {self.event_type} at {self.timestamp}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'event_type': self.event_type,
            'user_id': self.user_id,
            'policy_id': self.policy_id,
            'event_data': self.event_data,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'source_ip': self.source_ip,
            'user_agent': self.user_agent
        }

class AIToolUsage(db.Model):
    """Model for tracking AI tool usage and interactions."""
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    ai_tool = db.Column(db.String(100), nullable=False)  # 'chatgpt', 'claude', 'gemini', etc.
    interaction_type = db.Column(db.String(50), nullable=False)  # 'prompt', 'upload', 'download'
    risk_level = db.Column(db.String(20), default='low')  # 'low', 'medium', 'high', 'critical'
    data_classification = db.Column(db.String(50))  # 'public', 'internal', 'confidential', 'restricted'
    action_taken = db.Column(db.String(50))  # 'allowed', 'blocked', 'redacted', 'flagged'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<AIToolUsage {self.ai_tool} by user {self.user_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'ai_tool': self.ai_tool,
            'interaction_type': self.interaction_type,
            'risk_level': self.risk_level,
            'data_classification': self.data_classification,
            'action_taken': self.action_taken,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }


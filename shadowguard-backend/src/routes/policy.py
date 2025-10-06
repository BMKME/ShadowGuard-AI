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
from src.models.policy import Policy, AuditLog, AIToolUsage, db
from datetime import datetime

policy_bp = Blueprint('policy', __name__)

@policy_bp.route('/policies', methods=['GET'])
def get_policies():
    """Get all policies with optional filtering."""
    policy_type = request.args.get('type')
    is_active = request.args.get('active')
    
    query = Policy.query
    
    if policy_type:
        query = query.filter(Policy.policy_type == policy_type)
    
    if is_active is not None:
        query = query.filter(Policy.is_active == (is_active.lower() == 'true'))
    
    policies = query.all()
    return jsonify([policy.to_dict() for policy in policies])

@policy_bp.route('/policies', methods=['POST'])
def create_policy():
    """Create a new policy."""
    data = request.json
    
    # Validate required fields
    required_fields = ['name', 'policy_type', 'rules', 'created_by']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    policy = Policy(
        name=data['name'],
        description=data.get('description', ''),
        policy_type=data['policy_type'],
        rules=data['rules'],
        is_active=data.get('is_active', True),
        created_by=data['created_by']
    )
    
    try:
        db.session.add(policy)
        db.session.commit()
        
        # Log the policy creation
        audit_log = AuditLog(
            event_type='policy_created',
            user_id=data['created_by'],
            policy_id=policy.id,
            event_data={'policy_name': policy.name, 'policy_type': policy.policy_type},
            source_ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify(policy.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to create policy'}), 500

@policy_bp.route('/policies/<int:policy_id>', methods=['GET'])
def get_policy(policy_id):
    """Get a specific policy by ID."""
    policy = Policy.query.get_or_404(policy_id)
    return jsonify(policy.to_dict())

@policy_bp.route('/policies/<int:policy_id>', methods=['PUT'])
def update_policy(policy_id):
    """Update an existing policy."""
    policy = Policy.query.get_or_404(policy_id)
    data = request.json
    
    # Update fields if provided
    if 'name' in data:
        policy.name = data['name']
    if 'description' in data:
        policy.description = data['description']
    if 'policy_type' in data:
        policy.policy_type = data['policy_type']
    if 'rules' in data:
        policy.rules = data['rules']
    if 'is_active' in data:
        policy.is_active = data['is_active']
    
    policy.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        
        # Log the policy update
        audit_log = AuditLog(
            event_type='policy_updated',
            user_id=data.get('updated_by'),
            policy_id=policy.id,
            event_data={'policy_name': policy.name, 'changes': list(data.keys())},
            source_ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return jsonify(policy.to_dict())
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update policy'}), 500

@policy_bp.route('/policies/<int:policy_id>', methods=['DELETE'])
def delete_policy(policy_id):
    """Delete a policy (soft delete by setting is_active to False)."""
    policy = Policy.query.get_or_404(policy_id)
    
    # Soft delete by setting is_active to False
    policy.is_active = False
    policy.updated_at = datetime.utcnow()
    
    try:
        db.session.commit()
        
        # Log the policy deletion
        audit_log = AuditLog(
            event_type='policy_deleted',
            policy_id=policy.id,
            event_data={'policy_name': policy.name},
            source_ip=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(audit_log)
        db.session.commit()
        
        return '', 204
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete policy'}), 500

@policy_bp.route('/audit-logs', methods=['GET'])
def get_audit_logs():
    """Get audit logs with optional filtering."""
    event_type = request.args.get('event_type')
    user_id = request.args.get('user_id')
    policy_id = request.args.get('policy_id')
    limit = request.args.get('limit', 100, type=int)
    
    query = AuditLog.query
    
    if event_type:
        query = query.filter(AuditLog.event_type == event_type)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    if policy_id:
        query = query.filter(AuditLog.policy_id == policy_id)
    
    # Order by timestamp descending and limit results
    audit_logs = query.order_by(AuditLog.timestamp.desc()).limit(limit).all()
    
    return jsonify([log.to_dict() for log in audit_logs])

@policy_bp.route('/ai-usage', methods=['GET'])
def get_ai_usage():
    """Get AI tool usage statistics."""
    user_id = request.args.get('user_id')
    ai_tool = request.args.get('ai_tool')
    risk_level = request.args.get('risk_level')
    limit = request.args.get('limit', 100, type=int)
    
    query = AIToolUsage.query
    
    if user_id:
        query = query.filter(AIToolUsage.user_id == user_id)
    if ai_tool:
        query = query.filter(AIToolUsage.ai_tool == ai_tool)
    if risk_level:
        query = query.filter(AIToolUsage.risk_level == risk_level)
    
    # Order by timestamp descending and limit results
    usage_records = query.order_by(AIToolUsage.timestamp.desc()).limit(limit).all()
    
    return jsonify([record.to_dict() for record in usage_records])

@policy_bp.route('/ai-usage', methods=['POST'])
def log_ai_usage():
    """Log AI tool usage."""
    data = request.json
    
    # Validate required fields
    required_fields = ['user_id', 'ai_tool', 'interaction_type']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    usage_record = AIToolUsage(
        user_id=data['user_id'],
        ai_tool=data['ai_tool'],
        interaction_type=data['interaction_type'],
        risk_level=data.get('risk_level', 'low'),
        data_classification=data.get('data_classification'),
        action_taken=data.get('action_taken', 'allowed')
    )
    
    try:
        db.session.add(usage_record)
        db.session.commit()
        return jsonify(usage_record.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to log AI usage'}), 500


import pytest
import time
from redteam_framework.modules.c2 import C2Server, AgentBuilder, AgentStatus, TaskPriority

def test_agent_builder():
    code, agent_id = AgentBuilder.build('python', 'http://localhost:8080')
    assert len(agent_id) == 8
    assert 'C2_URL = "http://localhost:8080"' in code
    assert 'AGENT_ID' in code

def test_c2_server_init():
    config = {'listen_host': '127.0.0.1', 'listen_port': 9999}
    server = C2Server(config)
    assert server.host == '127.0.0.1'
    assert server.port == 9999
    assert len(server.agents) == 0

def test_agent_registration():
    config = {'listen_host': '127.0.0.1', 'listen_port': 9999}
    server = C2Server(config)
    
    agent_data = {
        'id': 'test_agent',
        'hostname': 'worker1',
        'os': 'Linux'
    }
    
    agent = server.register_agent(agent_data, '192.168.1.100')
    assert agent.id == 'test_agent'
    assert agent.ip == '192.168.1.100'
    assert agent.status == AgentStatus.ACTIVE

def test_task_creation():
    config = {'listen_host': '127.0.0.1', 'listen_port': 9999}
    server = C2Server(config)
    
    agent = server.register_agent({'id': 'test'}, '1.1.1.1')
    task = server.create_task('test', 'whoami', priority=TaskPriority.HIGH)
    
    assert task.command == 'whoami'
    assert task.priority == TaskPriority.HIGH
    
    pending = server.get_pending_tasks('test')
    assert len(pending) == 1
    assert pending[0]['id'] == task.id

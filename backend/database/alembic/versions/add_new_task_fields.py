"""add new task fields
Revision ID: 1234567890
Revises: 
Create Date: 2026-02-09 12:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
# revision identifiers, used by Alembic.
revision = '1234567890'
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.add_column('tasks', sa.Column('priority', sa.String(length=10), nullable=True))
    op.add_column('tasks', sa.Column('tags', sa.ARRAY(sa.Text()), nullable=True))
    op.add_column('tasks', sa.Column('due_date', sa.TIMESTAMP(), nullable=True))
    op.add_column('tasks', sa.Column('reminder_time', sa.TIMESTAMP(), nullable=True))
    op.add_column('tasks', sa.Column('recurrence_pattern', sa.String(length=20), nullable=True))
    op.add_column('tasks', sa.Column('parent_task_id', sa.Integer(), nullable=True))
def downgrade():
    op.drop_column('tasks', 'parent_task_id')
    op.drop_column('tasks', 'recurrence_pattern')
    op.drop_column('tasks', 'reminder_time')
    op.drop_column('tasks', 'due_date')
    op.drop_column('tasks', 'tags')
    op.drop_column('tasks', 'priority')
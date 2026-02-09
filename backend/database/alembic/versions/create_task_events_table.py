"""create task_events table
Revision ID: 0987654321
Revises: 1234567890
Create Date: 2026-02-09 12:05:00.000000
"""
from alembic import op
import sqlalchemy as sa
# revision identifiers, used by Alembic.
revision = '0987654321'
down_revision = '1234567890'
branch_labels = None
depends_on = None
def upgrade():
    op.create_table('task_events',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('event_type', sa.String(length=20), nullable=True),
    sa.Column('task_id', sa.Integer(), nullable=True),
    sa.Column('user_id', sa.String(length=255), nullable=True),
    sa.Column('task_data', sa.JSON(), nullable=True),
    sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
def downgrade():
    op.drop_table('task_events')
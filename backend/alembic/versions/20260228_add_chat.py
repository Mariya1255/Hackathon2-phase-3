"""add_chat_support

Revision ID: 20260228_add_chat
Revises: 20261113_1234567
Create Date: 2026-02-28

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from uuid import uuid4

# revision identifiers, used by Alembic.
revision = '20260228_add_chat'
down_revision = '20261113_1234567'
branch_labels = None
depends_on = None


def upgrade():
    # Create enum types explicitly first
    op.execute("CREATE TYPE taskpriority AS ENUM ('low', 'medium', 'high')")
    op.execute("CREATE TYPE messagerole AS ENUM ('user', 'assistant')")

    # Add columns to task table using existing enum type
    op.add_column('task', sa.Column('priority', postgresql.ENUM('low', 'medium', 'high', name='taskpriority', create_type=False), nullable=True))
    op.add_column('task', sa.Column('due_date', sa.TIMESTAMP(), nullable=True))

    # Create conversation table
    op.create_table('conversation',
        sa.Column('id', sa.UUID(), nullable=False, default=uuid4),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_conversation_user_id', 'conversation', ['user_id'], unique=False)

    # Create message table using existing enum type
    op.create_table('message',
        sa.Column('id', sa.UUID(), nullable=False, default=uuid4),
        sa.Column('conversation_id', sa.UUID(), nullable=False),
        sa.Column('role', postgresql.ENUM('user', 'assistant', name='messagerole', create_type=False), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversation.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_message_conversation_id', 'message', ['conversation_id'], unique=False)


def downgrade():
    op.drop_index('ix_message_conversation_id', table_name='message')
    op.drop_table('message')
    op.drop_index('ix_conversation_user_id', table_name='conversation')
    op.drop_table('conversation')
    op.drop_column('task', 'due_date')
    op.drop_column('task', 'priority')

    # Drop enum types
    postgresql.ENUM(name='messagerole').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='taskpriority').drop(op.get_bind(), checkfirst=True)

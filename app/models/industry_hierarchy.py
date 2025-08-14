from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Index
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import IndustryHierarchyLevel


class IndustryHierarchy(Base):
    """
    Industry Hierarchy Model
    
    Stores the complete hierarchical structure for industry classification:
    - Level 0: Top-level industries (e.g., "US Public Sector", "Automotive")
    - Level 1-5: Sub-divisions (e.g., "US Federal", "Civilian", "Department of Defense")
    
    This enables:
    - LLM exploration of industry categories
    - Frontend categorization tools
    - Hierarchical reporting and analytics
    - Future expansion to other industries
    
    Relationships:
    - Self-referencing hierarchical relationship (parent ↔ children)
    - One-to-many with customers (industry classification)
    
    Business Rules:
    - Each level can have multiple children
    - Root nodes (Level 0) have no parent
    - Supports unlimited depth (currently designed for 5 levels)
    - Soft deletes maintain referential integrity
    """
    __tablename__ = "industry_hierarchies"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Hierarchy information
    name = Column(String(255), nullable=False, index=True)  # Display name (e.g., "US Federal", "Department of Defense")
    code = Column(String(100), nullable=True, index=True)  # Short code (e.g., "US_FED", "DOD")
    description = Column(Text, nullable=True)  # Detailed description for LLM context
    
    # Hierarchy level and structure
    level = Column(Integer, nullable=False, index=True)  # 0=root, 1=first sub-division, etc.
    level_name = Column(String(50), nullable=False)  # Human-readable level name
    
    # Parent relationship (self-referencing)
    parent_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True)
    
    # Fast ancestor tracking for reporting (supports up to 5 levels)
    root_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    level1_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    level2_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    level3_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    level4_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    
    # Metadata for LLM and frontend
    sort_order = Column(Integer, nullable=True)  # Display order within same level
    is_leaf = Column(Boolean, default=False)  # True if no children (end of branch)
    is_active = Column(Boolean, default=True)  # Soft delete flag
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    # Note: Self-referencing relationships removed due to multiple foreign key conflicts
    # Use direct queries with parent_id, root_id, level1_id, etc. for hierarchy operations
    # parent = relationship('IndustryHierarchy', remote_side=[id], backref='children')
    # root = relationship('IndustryHierarchy', foreign_keys=[root_id], remote_side=[id])
    # level1 = relationship('IndustryHierarchy', foreign_keys=[level1_id], remote_side=[id])
    # level2 = relationship('IndustryHierarchy', foreign_keys=[level2_id], remote_side=[id])
    # level3 = relationship('IndustryHierarchy', foreign_keys=[level3_id], remote_side=[id])
    # level4 = relationship('IndustryHierarchy', foreign_keys=[level4_id], remote_side=[id])
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_industry_hierarchy_level_parent', 'level', 'parent_id'),
        Index('idx_industry_hierarchy_root_level', 'root_id', 'level'),
        Index('idx_industry_hierarchy_active', 'is_active'),
    )
    
    def __repr__(self):
        return f"<IndustryHierarchy(id={self.id}, name='{self.name}', level={self.level})>"
    
    # Note: Properties removed due to relationship conflicts
    # Use direct queries for hierarchy operations
    # @property
    # def full_path(self):
    #     """Get the full hierarchical path as a string"""
    #     if self.parent:
    #         return f"{self.parent.full_path} > {self.name}"
    #     return self.name
    
    # @property
    # def depth(self):
    #     """Get the depth of this node in the hierarchy"""
    #     if self.parent:
    #         return self.parent.depth + 1
    #     return 0

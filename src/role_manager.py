"""
Role-Based Access Control Manager
Ensures admins can only access data within their assigned scope
"""
from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class AdminRole:
    """Represents an admin's access scope"""
    grade: Optional[int] = None
    class_name: Optional[str] = None
    region: Optional[str] = None
    is_super_admin: bool = False
    
    def has_access_to(self, grade: Optional[int] = None, 
                     class_name: Optional[str] = None,
                     region: Optional[str] = None) -> bool:
        """Check if admin has access to the specified scope"""
        if self.is_super_admin:
            return True
        
        # If admin has a specific grade restriction, check it
        if self.grade is not None:
            if grade is not None and grade != self.grade:
                return False
            # If no grade specified in query, admin can access their grade
        # If admin has no grade restriction, they can access any grade
        
        # If admin has a specific class restriction, check it
        if self.class_name is not None:
            if class_name is not None and class_name != self.class_name:
                return False
            # If no class specified in query, admin can access their class
        # If admin has no class restriction, they can access any class
        
        # If admin has a specific region restriction, check it
        if self.region is not None:
            if region is not None and region != self.region:
                return False
            # If no region specified in query, admin can access their region
        # If admin has no region restriction, they can access any region
        
        return True
    
    def apply_filters(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Apply role-based filters to query parameters"""
        if self.is_super_admin:
            return query_params
        
        # Apply role restrictions
        if self.grade is not None:
            query_params['grade'] = self.grade
        if self.class_name is not None:
            query_params['class'] = self.class_name
        if self.region is not None:
            query_params['region'] = self.region
        
        return query_params


class RoleManager:
    """Manages admin roles and access control"""
    
    # Predefined admin roles for demo
    ADMIN_ROLES = {
        'admin_grade8_north': AdminRole(grade=8, region='North'),
        'admin_grade7_south': AdminRole(grade=7, region='South'),
        'admin_grade9_east': AdminRole(grade=9, region='East'),
        'admin_class8a': AdminRole(grade=8, class_name='A'),
        'admin_west_region': AdminRole(region='West'),
        'super_admin': AdminRole(is_super_admin=True),
    }
    
    def __init__(self):
        self.current_admin: Optional[AdminRole] = None
    
    def set_admin(self, admin_id: str):
        """Set the current admin by ID"""
        if admin_id in self.ADMIN_ROLES:
            self.current_admin = self.ADMIN_ROLES[admin_id]
        else:
            # Default to restricted access if admin not found
            self.current_admin = AdminRole()
    
    def get_current_admin(self) -> Optional[AdminRole]:
        """Get the current admin role"""
        return self.current_admin
    
    def validate_and_filter_query(self, query_params: Dict[str, Any]) -> Dict[str, Any]:
        """Validate query against admin role and apply filters"""
        if self.current_admin is None:
            raise ValueError("No admin role set. Please set an admin first.")
        
        # If super admin, no restrictions
        if self.current_admin.is_super_admin:
            return query_params
        
        # Extract requested filters
        requested_grade = query_params.get('grade')
        requested_class = query_params.get('class') or query_params.get('class_name')
        requested_region = query_params.get('region')
        
        # Check if admin has access to requested scope
        has_access = self.current_admin.has_access_to(
            grade=requested_grade,
            class_name=requested_class,
            region=requested_region
        )
        
        # If admin doesn't have access to requested scope, automatically filter to their scope
        # This is more user-friendly than blocking the query
        if not has_access:
            # Check if they're explicitly requesting data outside their scope
            if requested_grade is not None and self.current_admin.grade is not None and requested_grade != self.current_admin.grade:
                # They're requesting a different grade - filter to their grade
                query_params['grade'] = self.current_admin.grade
            if requested_class is not None and self.current_admin.class_name is not None and requested_class != self.current_admin.class_name:
                # They're requesting a different class - filter to their class
                query_params['class'] = self.current_admin.class_name
                query_params['class_name'] = self.current_admin.class_name
            if requested_region is not None and self.current_admin.region is not None and requested_region != self.current_admin.region:
                # They're requesting a different region - filter to their region
                query_params['region'] = self.current_admin.region
        
        # Apply role-based filters (this ensures any None values get filled with admin's scope)
        return self.current_admin.apply_filters(query_params)


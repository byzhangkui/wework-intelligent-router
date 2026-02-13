"""
智能路由引擎

The core routing engine that matches incoming customer messages
to the appropriate staff member based on routing rules, existing
assignments, and staff availability.
"""

import logging
import re
from datetime import datetime

from sqlalchemy import select, and_
from sqlalchemy.orm import Session

from app.models import RoutingRule, Staff, CustomerStaffRelation, MessageLog

logger = logging.getLogger(__name__)


class RoutingEngine:
    """Intelligent message routing engine."""

    def __init__(self, db: Session):
        self.db = db

    def route_message(
        self,
        from_external_userid: str,
        msg_type: str,
        content: str,
        msg_id: str,
    ) -> Staff | None:
        """
        Route an incoming customer message to the appropriate staff.

        Routing logic:
        1. Check if customer already has an assigned staff member
        2. If yes, route to existing staff (if available)
        3. If no, match routing rules by priority
        4. Find available staff based on matched rule
        5. Create assignment and log the routing
        """
        # Step 1: Check existing assignment
        existing_staff = self._get_existing_assignment(from_external_userid)
        if existing_staff and existing_staff.status == 1:
            self._log_message(
                msg_id=msg_id,
                from_external_userid=from_external_userid,
                to_userid=existing_staff.wework_userid,
                msg_type=msg_type,
                content=content,
                staff_id=existing_staff.id,
                rule_id=None,
            )
            return existing_staff

        # Step 2: Match routing rules
        matched_rule, target_staff = self._match_routing_rules(
            msg_type=msg_type,
            content=content,
            from_external_userid=from_external_userid,
        )

        if target_staff:
            # Step 3: Create or update assignment
            self._assign_customer(from_external_userid, target_staff.id)

            # Step 4: Log the routing
            self._log_message(
                msg_id=msg_id,
                from_external_userid=from_external_userid,
                to_userid=target_staff.wework_userid,
                msg_type=msg_type,
                content=content,
                staff_id=target_staff.id,
                rule_id=matched_rule.id if matched_rule else None,
            )
            return target_staff

        # Step 5: Fallback - assign to least busy available staff
        fallback_staff = self._get_least_busy_staff()
        if fallback_staff:
            self._assign_customer(from_external_userid, fallback_staff.id)
            self._log_message(
                msg_id=msg_id,
                from_external_userid=from_external_userid,
                to_userid=fallback_staff.wework_userid,
                msg_type=msg_type,
                content=content,
                staff_id=fallback_staff.id,
                rule_id=None,
            )
            return fallback_staff

        logger.warning("No available staff for customer %s", from_external_userid)
        return None

    def _get_existing_assignment(self, customer_external_userid: str) -> Staff | None:
        """Check if customer already has an assigned staff member."""
        stmt = (
            select(Staff)
            .join(
                CustomerStaffRelation,
                CustomerStaffRelation.staff_id == Staff.id,
            )
            .where(
                CustomerStaffRelation.customer_external_userid
                == customer_external_userid
            )
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def _match_routing_rules(
        self,
        msg_type: str,
        content: str,
        from_external_userid: str,
    ) -> tuple[RoutingRule | None, Staff | None]:
        """
        Match routing rules by priority (lower number = higher priority).

        Conditions format:
        {
            "msg_type": ["text", "image"],     # Match message type
            "keywords": ["关键词1", "关键词2"],  # Match keywords in content
            "regex": "pattern",                 # Regex match on content
        }
        """
        stmt = (
            select(RoutingRule)
            .where(RoutingRule.status == 1)
            .order_by(RoutingRule.priority.asc())
        )
        rules = self.db.execute(stmt).scalars().all()

        for rule in rules:
            if self._evaluate_conditions(rule.conditions, msg_type, content):
                # Find target staff
                staff = self._find_target_staff(rule)
                if staff:
                    return rule, staff

        return None, None

    def _evaluate_conditions(
        self, conditions: dict, msg_type: str, content: str
    ) -> bool:
        """Evaluate if a message matches the rule conditions."""
        # Check message type condition
        if "msg_type" in conditions:
            allowed_types = conditions["msg_type"]
            if isinstance(allowed_types, list) and msg_type not in allowed_types:
                return False
            elif isinstance(allowed_types, str) and msg_type != allowed_types:
                return False

        # Check keyword condition
        if "keywords" in conditions and content:
            keywords = conditions["keywords"]
            if not any(kw in content for kw in keywords):
                return False

        # Check regex condition
        if "regex" in conditions and content:
            pattern = conditions["regex"]
            if not re.search(pattern, content):
                return False

        return True

    def _find_target_staff(self, rule: RoutingRule) -> Staff | None:
        """Find an available staff member based on the routing rule target."""
        if rule.target_type == "staff":
            # Direct staff assignment
            stmt = select(Staff).where(
                and_(
                    Staff.id == rule.target_id,
                    Staff.status == 1,
                    Staff.current_customers < Staff.max_customers,
                )
            )
            return self.db.execute(stmt).scalar_one_or_none()

        elif rule.target_type == "department":
            # Find least busy staff in department
            stmt = (
                select(Staff)
                .where(
                    and_(
                        Staff.department == str(rule.target_id),
                        Staff.status == 1,
                        Staff.current_customers < Staff.max_customers,
                    )
                )
                .order_by(Staff.current_customers.asc())
                .limit(1)
            )
            return self.db.execute(stmt).scalar_one_or_none()

        return None

    def _get_least_busy_staff(self) -> Staff | None:
        """Fallback: Get the least busy online staff."""
        stmt = (
            select(Staff)
            .where(
                and_(
                    Staff.status == 1,
                    Staff.current_customers < Staff.max_customers,
                )
            )
            .order_by(Staff.current_customers.asc())
            .limit(1)
        )
        return self.db.execute(stmt).scalar_one_or_none()

    def _assign_customer(self, customer_external_userid: str, staff_id: int):
        """Create or update a customer-staff assignment."""
        # Check existing
        stmt = select(CustomerStaffRelation).where(
            CustomerStaffRelation.customer_external_userid == customer_external_userid
        )
        existing = self.db.execute(stmt).scalar_one_or_none()

        if existing:
            # Update existing assignment - decrement old staff count
            old_staff = self.db.get(Staff, existing.staff_id)
            if old_staff and old_staff.current_customers > 0:
                old_staff.current_customers -= 1

            existing.staff_id = staff_id
            existing.assigned_at = datetime.utcnow()
        else:
            relation = CustomerStaffRelation(
                customer_external_userid=customer_external_userid,
                staff_id=staff_id,
            )
            self.db.add(relation)

        # Increment new staff count
        new_staff = self.db.get(Staff, staff_id)
        if new_staff:
            new_staff.current_customers += 1

        self.db.commit()

    def _log_message(
        self,
        msg_id: str,
        from_external_userid: str,
        to_userid: str,
        msg_type: str,
        content: str,
        staff_id: int | None,
        rule_id: int | None,
    ):
        """Log the message and routing decision."""
        log = MessageLog(
            msg_id=msg_id,
            from_external_userid=from_external_userid,
            to_userid=to_userid,
            msg_type=msg_type,
            content=content,
            routed_to_staff_id=staff_id,
            route_rule_id=rule_id,
        )
        self.db.add(log)
        self.db.commit()

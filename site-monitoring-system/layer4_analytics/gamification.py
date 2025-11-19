"""
Layer 4: Gamification System
Incentivizes safety compliance through game mechanics.
"""
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import logging

from shared.models import GamificationScore, SafetyIncident, AlertSeverity
from shared.utils import setup_logging


logger = setup_logging(__name__)


class GamificationEngine:
    """
    Gamification engine for safety compliance.

    Features:
    - Points and badges
    - Leaderboards
    - Streaks
    - Achievements
    - Team competitions
    """

    def __init__(self):
        self.user_scores: Dict[str, GamificationScore] = {}
        self.team_scores: Dict[str, Dict] = {}

        # Badge definitions
        self.badges = self._define_badges()

        # Point values
        self.point_values = {
            'no_incidents_day': 10,
            'ppe_compliance': 5,
            'hazard_reported': 15,
            'safety_training_completed': 20,
            'week_no_incidents': 50,
            'month_no_incidents': 200
        }

        logger.info("Initialized Gamification Engine")

    def _define_badges(self) -> Dict:
        """Define achievement badges"""
        return {
            'safety_star': {
                'name': 'Safety Star',
                'description': '7 days without incidents',
                'icon': '⭐',
                'criteria': {'streak_days': 7}
            },
            'safety_hero': {
                'name': 'Safety Hero',
                'description': '30 days without incidents',
                'icon': '🦸',
                'criteria': {'streak_days': 30}
            },
            'safety_legend': {
                'name': 'Safety Legend',
                'description': '100 days without incidents',
                'icon': '👑',
                'criteria': {'streak_days': 100}
            },
            'ppe_champion': {
                'name': 'PPE Champion',
                'description': '100% PPE compliance for 30 days',
                'icon': '🛡️',
                'criteria': {'ppe_compliance_days': 30}
            },
            'hazard_hunter': {
                'name': 'Hazard Hunter',
                'description': 'Reported 10 hazards',
                'icon': '🔍',
                'criteria': {'hazards_reported': 10}
            },
            'team_player': {
                'name': 'Team Player',
                'description': 'Team had no incidents for 7 days',
                'icon': '🤝',
                'criteria': {'team_streak_days': 7}
            },
            'training_ace': {
                'name': 'Training Ace',
                'description': 'Completed all safety training',
                'icon': '🎓',
                'criteria': {'trainings_completed': 10}
            }
        }

    def get_user_score(self, user_id: str) -> GamificationScore:
        """Get or create user score"""
        if user_id not in self.user_scores:
            self.user_scores[user_id] = GamificationScore(
                user_id=user_id,
                safety_score=100.0  # Start at 100
            )

        return self.user_scores[user_id]

    def record_safe_day(self, user_id: str, team_id: Optional[str] = None) -> Dict:
        """
        Record a day without incidents for user.

        Args:
            user_id: User identifier
            team_id: Team identifier (optional)

        Returns:
            Updated score and achievements
        """
        score = self.get_user_score(user_id)

        # Increment streak
        score.streak_days += 1

        # Award points
        points_earned = self.point_values['no_incidents_day']
        score.points += points_earned

        # Check for weekly milestone
        if score.streak_days > 0 and score.streak_days % 7 == 0:
            bonus_points = self.point_values['week_no_incidents']
            score.points += bonus_points
            points_earned += bonus_points

        # Update level
        score.level = self._calculate_level(score.points)

        # Check for new badges
        new_badges = self._check_badge_eligibility(score)

        # Update team score
        if team_id:
            score.team_id = team_id
            self._update_team_score(team_id, points_earned)

        score.last_updated = datetime.utcnow()

        logger.info(
            f"User {user_id} safe day recorded. "
            f"Streak: {score.streak_days}, Points: +{points_earned}"
        )

        return {
            'user_id': user_id,
            'points_earned': points_earned,
            'total_points': score.points,
            'streak_days': score.streak_days,
            'level': score.level,
            'new_badges': new_badges
        }

    def record_incident(
        self,
        user_id: str,
        incident: SafetyIncident,
        team_id: Optional[str] = None
    ) -> Dict:
        """
        Record safety incident (negative impact on score).

        Args:
            user_id: User identifier
            incident: Safety incident
            team_id: Team identifier (optional)

        Returns:
            Updated score
        """
        score = self.get_user_score(user_id)

        # Reset streak
        old_streak = score.streak_days
        score.streak_days = 0

        # Deduct points based on severity
        points_deducted = self._calculate_incident_penalty(incident)
        score.points = max(0, score.points - points_deducted)

        # Reduce safety score
        safety_impact = {
            AlertSeverity.CRITICAL: -20,
            AlertSeverity.HIGH: -10,
            AlertSeverity.MEDIUM: -5,
            AlertSeverity.LOW: -2
        }

        score.safety_score = max(
            0,
            score.safety_score + safety_impact.get(incident.severity, -5)
        )

        # Update level
        score.level = self._calculate_level(score.points)

        # Update team
        if team_id:
            score.team_id = team_id
            self._update_team_incident(team_id, incident)

        score.last_updated = datetime.utcnow()

        logger.warning(
            f"User {user_id} incident recorded. "
            f"Streak broken ({old_streak} days), Points: -{points_deducted}"
        )

        return {
            'user_id': user_id,
            'points_deducted': points_deducted,
            'total_points': score.points,
            'streak_broken': old_streak,
            'safety_score': score.safety_score,
            'level': score.level
        }

    def record_hazard_report(self, user_id: str, team_id: Optional[str] = None) -> Dict:
        """Record that user reported a hazard (positive points)"""
        score = self.get_user_score(user_id)

        points_earned = self.point_values['hazard_reported']
        score.points += points_earned
        score.incidents_prevented += 1

        # Check for badges
        new_badges = self._check_badge_eligibility(score)

        score.level = self._calculate_level(score.points)
        score.last_updated = datetime.utcnow()

        if team_id:
            self._update_team_score(team_id, points_earned)

        logger.info(f"User {user_id} reported hazard. Points: +{points_earned}")

        return {
            'user_id': user_id,
            'points_earned': points_earned,
            'total_points': score.points,
            'new_badges': new_badges,
            'level': score.level
        }

    def _calculate_level(self, points: int) -> int:
        """Calculate user level based on points"""
        # Level formula: level = floor(sqrt(points / 100))
        import math
        return max(1, int(math.sqrt(points / 100)))

    def _calculate_incident_penalty(self, incident: SafetyIncident) -> int:
        """Calculate point penalty for incident"""
        penalties = {
            AlertSeverity.CRITICAL: 100,
            AlertSeverity.HIGH: 50,
            AlertSeverity.MEDIUM: 25,
            AlertSeverity.LOW: 10,
            AlertSeverity.INFO: 5
        }

        return penalties.get(incident.severity, 10)

    def _check_badge_eligibility(self, score: GamificationScore) -> List[str]:
        """Check if user earned any new badges"""
        new_badges = []

        for badge_id, badge_def in self.badges.items():
            # Skip if already earned
            if badge_id in score.badges:
                continue

            # Check criteria
            criteria = badge_def['criteria']
            eligible = True

            if 'streak_days' in criteria:
                eligible = eligible and score.streak_days >= criteria['streak_days']

            if 'hazards_reported' in criteria:
                eligible = eligible and score.incidents_prevented >= criteria['hazards_reported']

            # Add more criteria checks as needed

            if eligible:
                score.badges.append(badge_id)
                new_badges.append(badge_id)
                logger.info(f"Badge earned: {badge_def['name']} by user {score.user_id}")

        return new_badges

    def _update_team_score(self, team_id: str, points: int):
        """Update team score"""
        if team_id not in self.team_scores:
            self.team_scores[team_id] = {
                'team_id': team_id,
                'total_points': 0,
                'members': set(),
                'incidents': 0,
                'streak_days': 0
            }

        self.team_scores[team_id]['total_points'] += points

    def _update_team_incident(self, team_id: str, incident: SafetyIncident):
        """Record team incident"""
        if team_id in self.team_scores:
            self.team_scores[team_id]['incidents'] += 1
            self.team_scores[team_id]['streak_days'] = 0

    def get_leaderboard(
        self,
        scope: str = "global",
        team_id: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict]:
        """
        Get leaderboard rankings.

        Args:
            scope: Leaderboard scope (global, team, weekly)
            team_id: Team ID for team leaderboard
            limit: Number of entries to return

        Returns:
            Ranked list of users/teams
        """
        if scope == "team" and team_id:
            # Filter by team
            scores = [
                s for s in self.user_scores.values()
                if s.team_id == team_id
            ]
        else:
            # Global leaderboard
            scores = list(self.user_scores.values())

        # Sort by points
        sorted_scores = sorted(scores, key=lambda s: s.points, reverse=True)

        # Format leaderboard
        leaderboard = []
        for rank, score in enumerate(sorted_scores[:limit], start=1):
            leaderboard.append({
                'rank': rank,
                'user_id': score.user_id,
                'points': score.points,
                'level': score.level,
                'safety_score': score.safety_score,
                'streak_days': score.streak_days,
                'badges': len(score.badges),
                'badge_list': score.badges
            })

        return leaderboard

    def get_team_leaderboard(self, limit: int = 10) -> List[Dict]:
        """Get team leaderboard"""
        sorted_teams = sorted(
            self.team_scores.values(),
            key=lambda t: t['total_points'],
            reverse=True
        )

        leaderboard = []
        for rank, team in enumerate(sorted_teams[:limit], start=1):
            leaderboard.append({
                'rank': rank,
                'team_id': team['team_id'],
                'total_points': team['total_points'],
                'members': len(team['members']),
                'incidents': team['incidents'],
                'streak_days': team['streak_days']
            })

        return leaderboard

    def get_user_dashboard(self, user_id: str) -> Dict:
        """Get comprehensive dashboard for user"""
        score = self.get_user_score(user_id)

        # Get user rank
        all_scores = sorted(
            self.user_scores.values(),
            key=lambda s: s.points,
            reverse=True
        )
        rank = next(
            (i + 1 for i, s in enumerate(all_scores) if s.user_id == user_id),
            None
        )

        # Get badge details
        earned_badges = [
            {
                'id': badge_id,
                **self.badges[badge_id]
            }
            for badge_id in score.badges
        ]

        return {
            'user_id': user_id,
            'rank': rank,
            'total_users': len(self.user_scores),
            'points': score.points,
            'level': score.level,
            'safety_score': score.safety_score,
            'streak_days': score.streak_days,
            'incidents_prevented': score.incidents_prevented,
            'compliance_rate': score.compliance_rate,
            'badges': earned_badges,
            'team_id': score.team_id,
            'last_updated': score.last_updated.isoformat()
        }

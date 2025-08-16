"""
Mastery Tracking System
Tracks per-skill mastery, detects misconceptions, and suggests next learning items
"""

import sqlite3
import json
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import math
from config import config

class MasteryTracker:
    def __init__(self, db_path: str = "data/mastery.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize the mastery tracking database"""
        import os
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create mastery table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mastery (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                skill TEXT NOT NULL,
                subject TEXT NOT NULL,
                mastery_level REAL DEFAULT 0.0,
                attempts INTEGER DEFAULT 0,
                correct_attempts INTEGER DEFAULT 0,
                last_attempt TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, skill)
            )
        ''')
        
        # Create misconception tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS misconceptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                skill TEXT NOT NULL,
                misconception_tag TEXT NOT NULL,
                frequency INTEGER DEFAULT 1,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create attempt history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                skill TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT,
                correct BOOLEAN NOT NULL,
                difficulty INTEGER DEFAULT 1,
                misconceptions TEXT,  -- JSON array of misconception tags
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def update_mastery(self, student_id: str, skill: str, subject: str, 
                      correct: bool, difficulty: int = 1, 
                      misconceptions: List[str] = None) -> float:
        """
        Update mastery level for a skill based on attempt result
        
        Args:
            student_id: Unique student identifier
            skill: Skill identifier (e.g., "ALG.QE.DISC")
            subject: Subject name
            correct: Whether the attempt was correct
            difficulty: Question difficulty (1-5)
            misconceptions: List of misconception tags detected
            
        Returns:
            Updated mastery level (0.0 to 1.0)
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get current mastery level
            cursor.execute('''
                SELECT mastery_level, attempts, correct_attempts 
                FROM mastery 
                WHERE student_id = ? AND skill = ?
            ''', (student_id, skill))
            
            result = cursor.fetchone()
            
            if result:
                current_mastery, attempts, correct_attempts = result
            else:
                current_mastery, attempts, correct_attempts = 0.0, 0, 0
            
            # Calculate new mastery level
            new_mastery = self._calculate_mastery_update(
                current_mastery, correct, difficulty
            )
            
            # Update mastery record
            if result:
                cursor.execute('''
                    UPDATE mastery 
                    SET mastery_level = ?, attempts = ?, correct_attempts = ?, 
                        last_attempt = CURRENT_TIMESTAMP
                    WHERE student_id = ? AND skill = ?
                ''', (new_mastery, attempts + 1, correct_attempts + (1 if correct else 0),
                      student_id, skill))
            else:
                cursor.execute('''
                    INSERT INTO mastery (student_id, skill, subject, mastery_level, 
                                       attempts, correct_attempts, last_attempt)
                    VALUES (?, ?, ?, ?, 1, ?, CURRENT_TIMESTAMP)
                ''', (student_id, skill, subject, new_mastery, 1 if correct else 0))
            
            # Track misconceptions
            if misconceptions:
                self._track_misconceptions(student_id, skill, misconceptions)
            
            conn.commit()
            return new_mastery
            
        finally:
            conn.close()
    
    def _calculate_mastery_update(self, current_mastery: float, correct: bool, 
                                difficulty: int) -> float:
        """
        Calculate mastery update using the mastery formula
        
        Formula: k = 0.18 + 0.04*(difficulty-1)
        Update: mastery += (correct ? k : -0.7*k)
        """
        k = config.MASTERY_UPDATE_RATE + config.DIFFICULTY_BONUS * (difficulty - 1)
        
        if correct:
            new_mastery = current_mastery + k
        else:
            new_mastery = current_mastery - config.INCORRECT_PENALTY * k
        
        # Clamp between 0 and 1
        return max(0.0, min(1.0, new_mastery))
    
    def _track_misconceptions(self, student_id: str, skill: str, 
                             misconceptions: List[str]):
        """Track misconception frequency for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            for misconception in misconceptions:
                # Check if misconception already exists
                cursor.execute('''
                    SELECT id, frequency FROM misconceptions 
                    WHERE student_id = ? AND skill = ? AND misconception_tag = ?
                ''', (student_id, skill, misconception))
                
                result = cursor.fetchone()
                
                if result:
                    # Update existing misconception
                    misconception_id, frequency = result
                    cursor.execute('''
                        UPDATE misconceptions 
                        SET frequency = ?, last_seen = CURRENT_TIMESTAMP
                        WHERE id = ?
                    ''', (frequency + 1, misconception_id))
                else:
                    # Insert new misconception
                    cursor.execute('''
                        INSERT INTO misconceptions (student_id, skill, misconception_tag)
                        VALUES (?, ?, ?)
                    ''', (student_id, skill, misconception))
            
            conn.commit()
            
        finally:
            conn.close()
    
    def get_mastery_level(self, student_id: str, skill: str) -> float:
        """Get current mastery level for a skill"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT mastery_level FROM mastery 
                WHERE student_id = ? AND skill = ?
            ''', (student_id, skill))
            
            result = cursor.fetchone()
            return result[0] if result else 0.0
            
        finally:
            conn.close()
    
    def get_skill_progress(self, student_id: str, subject: str = None) -> Dict[str, float]:
        """Get mastery levels for all skills or subject-specific skills"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if subject:
                cursor.execute('''
                    SELECT skill, mastery_level FROM mastery 
                    WHERE student_id = ? AND subject = ?
                ''', (student_id, subject))
            else:
                cursor.execute('''
                    SELECT skill, mastery_level FROM mastery 
                    WHERE student_id = ?
                ''', (student_id,))
            
            results = cursor.fetchall()
            return {skill: mastery for skill, mastery in results}
            
        finally:
            conn.close()
    
    def get_misconceptions(self, student_id: str, skill: str = None) -> List[Dict]:
        """Get misconception data for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            if skill:
                cursor.execute('''
                    SELECT misconception_tag, frequency, first_seen, last_seen
                    FROM misconceptions 
                    WHERE student_id = ? AND skill = ?
                    ORDER BY frequency DESC
                ''', (student_id, skill))
            else:
                cursor.execute('''
                    SELECT skill, misconception_tag, frequency, first_seen, last_seen
                    FROM misconceptions 
                    WHERE student_id = ?
                    ORDER BY frequency DESC
                ''', (student_id,))
            
            results = cursor.fetchall()
            
            misconceptions = []
            for row in results:
                if skill:
                    misconception_tag, frequency, first_seen, last_seen = row
                    misconceptions.append({
                        "tag": misconception_tag,
                        "frequency": frequency,
                        "first_seen": first_seen,
                        "last_seen": last_seen
                    })
                else:
                    skill_name, misconception_tag, frequency, first_seen, last_seen = row
                    misconceptions.append({
                        "skill": skill_name,
                        "tag": misconception_tag,
                        "frequency": frequency,
                        "first_seen": first_seen,
                        "last_seen": last_seen
                    })
            
            return misconceptions
            
        finally:
            conn.close()
    
    def suggest_next_skill(self, student_id: str, subject: str) -> Dict:
        """
        Suggest the next skill to practice based on mastery levels
        
        Returns:
            Dict with suggested skill and reasoning
        """
        # Get current mastery levels for the subject
        skill_progress = self.get_skill_progress(student_id, subject)
        
        # Get all skills for the subject
        all_skills = []
        for chapter, skills in config.SKILL_GRAPH.get(subject, {}).items():
            all_skills.extend(skills)
        
        # Find skills with low mastery (below 0.7)
        low_mastery_skills = []
        for skill in all_skills:
            mastery = skill_progress.get(skill, 0.0)
            if mastery < 0.7:
                low_mastery_skills.append((skill, mastery))
        
        if low_mastery_skills:
            # Sort by mastery level (lowest first)
            low_mastery_skills.sort(key=lambda x: x[1])
            suggested_skill = low_mastery_skills[0][0]
            reasoning = f"Low mastery level ({low_mastery_skills[0][1]:.2f})"
        else:
            # All skills have good mastery, suggest review or advanced topics
            suggested_skill = all_skills[0] if all_skills else "general"
            reasoning = "All skills mastered, suggesting review"
        
        return {
            "skill": suggested_skill,
            "reasoning": reasoning,
            "mastery_level": skill_progress.get(suggested_skill, 0.0)
        }
    
    def get_learning_recommendations(self, student_id: str, subject: str) -> List[Dict]:
        """Get personalized learning recommendations"""
        recommendations = []
        
        # Get misconception data
        misconceptions = self.get_misconceptions(student_id)
        skill_misconceptions = {}
        
        for mc in misconceptions:
            skill = mc.get("skill", "unknown")
            if skill not in skill_misconceptions:
                skill_misconceptions[skill] = []
            skill_misconceptions[skill].append(mc)
        
        # Get skill progress
        skill_progress = self.get_skill_progress(student_id, subject)
        
        # Generate recommendations
        for skill, mastery in skill_progress.items():
            if mastery < 0.5:
                # Low mastery - suggest practice
                recommendations.append({
                    "type": "practice",
                    "skill": skill,
                    "priority": "high",
                    "reason": f"Low mastery level ({mastery:.2f})"
                })
            
            # Check for misconceptions
            if skill in skill_misconceptions:
                frequent_misconceptions = [
                    mc for mc in skill_misconceptions[skill] 
                    if mc["frequency"] >= 2
                ]
                
                if frequent_misconceptions:
                    recommendations.append({
                        "type": "remediation",
                        "skill": skill,
                        "priority": "high",
                        "reason": f"Frequent misconceptions: {[mc['tag'] for mc in frequent_misconceptions]}"
                    })
        
        return recommendations
    
    def get_progress_summary(self, student_id: str) -> Dict:
        """Get comprehensive progress summary for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Get overall statistics
            cursor.execute('''
                SELECT COUNT(*), AVG(mastery_level), SUM(attempts), SUM(correct_attempts)
                FROM mastery 
                WHERE student_id = ?
            ''', (student_id,))
            
            total_skills, avg_mastery, total_attempts, total_correct = cursor.fetchone()
            
            # Get subject-wise breakdown
            cursor.execute('''
                SELECT subject, COUNT(*), AVG(mastery_level)
                FROM mastery 
                WHERE student_id = ?
                GROUP BY subject
            ''', (student_id,))
            
            subject_breakdown = {}
            for subject, skill_count, subject_avg_mastery in cursor.fetchall():
                subject_breakdown[subject] = {
                    "skill_count": skill_count,
                    "avg_mastery": subject_avg_mastery or 0.0
                }
            
            # Get recent activity
            cursor.execute('''
                SELECT skill, correct, difficulty, timestamp
                FROM attempts 
                WHERE student_id = ?
                ORDER BY timestamp DESC
                LIMIT 10
            ''', (student_id,))
            
            recent_activity = []
            for skill, correct, difficulty, timestamp in cursor.fetchall():
                recent_activity.append({
                    "skill": skill,
                    "correct": bool(correct),
                    "difficulty": difficulty,
                    "timestamp": timestamp
                })
            
            return {
                "total_skills": total_skills or 0,
                "avg_mastery": avg_mastery or 0.0,
                "total_attempts": total_attempts or 0,
                "total_correct": total_correct or 0,
                "accuracy_rate": (total_correct / total_attempts) if total_attempts else 0.0,
                "subject_breakdown": subject_breakdown,
                "recent_activity": recent_activity
            }
            
        finally:
            conn.close()

# Global mastery tracker instance
mastery_tracker = MasteryTracker()

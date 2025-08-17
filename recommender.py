# recommender.py
# Enhanced recommendation engine for student performance interventions

import pandas as pd
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta

class Recommender:
    def __init__(self):
        """
        Initializes the enhanced recommendation engine with subject-specific strategies
        and intervention templates.
        """
        self.subject_strategies = {
            'Mathematics': {
                'low_performance': "Focus on fundamental concepts using visual aids and step-by-step problem solving. Consider using math manipulatives and graphical representations.",
                'cramming': "Establish daily problem-solving practice (15-20 minutes) rather than intensive study sessions. Use spaced repetition for formulas.",
                'attendance': "Math builds on previous concepts - missing classes creates knowledge gaps. Arrange catch-up sessions for missed topics."
            },
            'English': {
                'low_performance': "Encourage daily reading (20 minutes) and regular writing practice. Focus on vocabulary building and comprehension strategies.",
                'cramming': "Consistent reading and writing practice is key. Create a daily journal and vocabulary log.",
                'attendance': "Language skills develop through consistent exposure. Provide additional reading materials for missed lessons."
            },
            'Science': {
                'low_performance': "Use hands-on experiments and real-world applications. Break complex concepts into smaller, manageable parts.",
                'cramming': "Science requires understanding, not memorization. Focus on concept mapping and practical applications.",
                'attendance': "Lab work and demonstrations are crucial. Arrange make-up lab sessions for missed experiments."
            },
            'Social Studies': {
                'low_performance': "Use multimedia resources, timelines, and current events connections. Encourage discussion and debate.",
                'cramming': "Focus on understanding cause-and-effect relationships rather than memorizing dates and facts.",
                'attendance': "Class discussions and group work are essential. Provide notes and arrange peer study sessions."
            }
        }
        
        self.intervention_resources = {
            'High': {
                'immediate_actions': [
                    "Schedule emergency parent-teacher conference within 48 hours",
                    "Assign dedicated academic mentor",
                    "Develop individualized learning plan (ILP)",
                    "Consider temporary reduced course load"
                ],
                'support_resources': [
                    "Daily check-ins with guidance counselor",
                    "Access to tutoring center (minimum 3 hours/week)",
                    "Peer buddy system assignment",
                    "Modified assessment timeline if needed"
                ]
            },
            'Medium': {
                'immediate_actions': [
                    "Parent notification within one week",
                    "Weekly progress monitoring",
                    "Study skills workshop enrollment"
                ],
                'support_resources': [
                    "Bi-weekly tutoring sessions",
                    "Study group participation",
                    "Additional practice materials",
                    "Progress tracking chart"
                ]
            },
            'Low': {
                'immediate_actions': [
                    "Positive reinforcement and encouragement",
                    "Monthly progress review"
                ],
                'support_resources': [
                    "Optional enrichment activities",
                    "Peer tutoring opportunities (as tutor)",
                    "Advanced project assignments"
                ]
            }
        }

    def generate_recommendation(self, student_record: pd.Series, prediction: str, 
                                  confidence: Optional[float] = None) -> Dict[str, any]:
        """
        Generates comprehensive recommendations for a single student.

        Args:
            student_record (pd.Series): Student data including performance metrics
            prediction (str): Model's predicted risk category ('Failing', 'At-Risk', 'Safe')
            confidence (float, optional): Model's confidence score (0-1)

        Returns:
            Dict: Comprehensive recommendation package with priority, actions, and resources
        """
        if prediction == 'Safe':
            return self._generate_safe_student_recommendation(student_record)

        # Determine urgency level and gather issues
        urgency_level, identified_issues = self._assess_urgency(student_record, prediction, confidence)
        
        # Generate specific recommendations
        recommendations = self._generate_specific_recommendations(student_record, identified_issues)
        
        # Get subject-specific advice
        subject_advice = self._get_subject_specific_advice(student_record, identified_issues)
        
        # Compile intervention package
        intervention_package = self._compile_intervention_package(urgency_level, recommendations, subject_advice)
        
        # Add timeline and follow-up schedule
        timeline = self._create_intervention_timeline(urgency_level, identified_issues)
        
        return {
            'student_id': student_record.get('student_id', 'Unknown'),
            'student_name': student_record.get('student_name', 'Unknown'),
            'subject': student_record.get('subject_name', 'Unknown'),
            'prediction': prediction,
            'confidence': confidence,
            'urgency_level': urgency_level,
            'primary_issues': identified_issues,
            'recommendations': recommendations,
            'subject_specific_advice': subject_advice,
            'intervention_package': intervention_package,
            'timeline': timeline,
            'generated_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    def _generate_safe_student_recommendation(self, student_record: pd.Series) -> Dict[str, any]:
        """Generate recommendations for students performing well."""
        subject = student_record.get('subject_name', 'the subject')
        
        # Check for potential enrichment opportunities
        enrichment_suggestions = []
        
        if student_record.get('avg_score', 0) > 90:
            enrichment_suggestions.append(f"Excellent performance in {subject}! Consider advanced project work or peer tutoring opportunities.")
        
        if student_record.get('attendance_percentage', 0) > 95:
            enrichment_suggestions.append("Outstanding attendance. Student could serve as a positive role model for others.")
        
        if not enrichment_suggestions:
            enrichment_suggestions.append(f"Student is performing well in {subject}. Encourage continued effort and consider leadership opportunities.")

        return {
            'student_id': student_record.get('student_id', 'Unknown'),
            'student_name': student_record.get('student_name', 'Unknown'),
            'subject': student_record.get('subject_name', 'Unknown'),
            'prediction': 'Safe',
            'urgency_level': 'Low',
            'primary_issues': ['None - Performing Well'],
            'recommendations': enrichment_suggestions,
            'subject_specific_advice': "Continue current study strategies and consider helping struggling peers.",
            'intervention_package': self.intervention_resources['Low'],
            'timeline': {'review_date': (datetime.now() + timedelta(weeks=4)).strftime("%Y-%m-%d")},
            'generated_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

    def _assess_urgency(self, student_record: pd.Series, prediction: str, 
                          confidence: Optional[float] = None) -> Tuple[str, List[str]]:
        """
        Assess the urgency level and identify specific issues.
        
        Returns:
            Tuple[str, List[str]]: (urgency_level, list_of_issues)
        """
        issues = []
        urgency_factors = 0
        
        # Critical attendance issue
        attendance = student_record.get('attendance_percentage', 100)
        if attendance < 70:
            issues.append('Critical Attendance')
            urgency_factors += 3
        elif attendance < 80:
            issues.append('Low Attendance')
            urgency_factors += 2
        elif attendance < 90:
            issues.append('Moderate Attendance Concern')
            urgency_factors += 1

        # Performance issues
        avg_score = student_record.get('avg_score', 100)
        if avg_score < 40:
            issues.append('Severe Performance Decline')
            urgency_factors += 3
        elif avg_score < 60:
            issues.append('Poor Performance')
            urgency_factors += 2
        elif avg_score < 70:
            issues.append('Below Average Performance')
            urgency_factors += 1

        # Cramming behavior
        cramming_index = student_record.get('cramming_index', 0)
        if cramming_index > 0.5:
            issues.append('Severe Study Habit Issues')
            urgency_factors += 2
        elif cramming_index > 0.3:
            issues.append('Poor Study Habits')
            urgency_factors += 1

        # Declining trend
        score_trend = student_record.get('score_trend', 0)
        if score_trend < -10:
            issues.append('Rapid Performance Decline')
            urgency_factors += 2
        elif score_trend < -5:
            issues.append('Declining Performance Trend')
            urgency_factors += 1

        # CA performance
        avg_ca_score = student_record.get('avg_ca_score', 100)
        if avg_ca_score < 40:
            issues.append('Poor Continuous Assessment Performance')
            urgency_factors += 2
        elif avg_ca_score < 60:
            issues.append('Low Continuous Assessment Performance')
            urgency_factors += 1

        # Prediction confidence factor
        if confidence and confidence > 0.9 and prediction in ['Failing', 'At-Risk']:
            urgency_factors += 1
            issues.append('High Confidence Negative Prediction')

        # Determine urgency level
        if urgency_factors >= 5 or prediction == 'Failing':
            urgency_level = 'High'
        elif urgency_factors >= 2 or prediction == 'At-Risk':
            urgency_level = 'Medium'
        else:
            urgency_level = 'Low'

        return urgency_level, issues

    def _generate_specific_recommendations(self, student_record: pd.Series, 
                                           issues: List[str]) -> List[str]:
        """Generate specific recommendations based on identified issues."""
        recommendations = []
        subject = student_record.get('subject_name', 'this subject')
        
        for issue in issues:
            if 'Attendance' in issue:
                attendance = student_record.get('attendance_percentage', 100)
                if 'Critical' in issue:
                    recommendations.append(
                        f"URGENT: Attendance is critically low ({attendance:.1f}%). "
                        "Immediate parent conference required. Consider attendance intervention plan."
                    )
                else:
                    recommendations.append(
                        f"Attendance concern ({attendance:.1f}%) in {subject}. "
                        "Monitor daily attendance and identify barriers to regular attendance."
                    )
            
            elif 'Performance' in issue:
                avg_score = student_record.get('avg_score', 0)
                if 'Severe' in issue:
                    recommendations.append(
                        f"Critical performance issue (average: {avg_score:.1f}%). "
                        "Immediate academic intervention required. Consider diagnostic assessment."
                    )
                else:
                    recommendations.append(
                        f"Performance below expectations (average: {avg_score:.1f}%) in {subject}. "
                        "Targeted skill-building and additional support needed."
                    )
            
            elif 'Study Habit' in issue:
                cramming_index = student_record.get('cramming_index', 0)
                recommendations.append(
                    f"Inconsistent study patterns detected (cramming index: {cramming_index:.2f}). "
                    "Study skills intervention and time management training recommended."
                )
            
            elif 'Declining' in issue:
                score_trend = student_record.get('score_trend', 0)
                recommendations.append(
                    f"Performance trending downward ({score_trend:.1f} point decline). "
                    "Investigate underlying causes and implement progress monitoring."
                )
            
            elif 'Continuous Assessment' in issue:
                ca_score = student_record.get('avg_ca_score', 0)
                recommendations.append(
                    f"Poor continuous assessment performance ({ca_score:.1f}%). "
                    "Focus on homework completion and regular assignment submission."
                )

        return recommendations

    def _get_subject_specific_advice(self, student_record: pd.Series, 
                                     issues: List[str]) -> str:
        """Get subject-specific intervention strategies."""
        subject = student_record.get('subject_name', '').title()
        
        # Map subject variations to standard names
        subject_mapping = {
            'Math': 'Mathematics',
            'Maths': 'Mathematics',
            'Sciences': 'Science',
            'History': 'Social Studies',
            'Geography': 'Social Studies',
            'Literature': 'English',
            'Language Arts': 'English'
        }
        
        subject = subject_mapping.get(subject, subject)
        
        if subject not in self.subject_strategies:
            return "Implement general study skills support and regular progress monitoring."
        
        advice_parts = []
        
        # Get specific advice based on issues
        for issue in issues:
            if 'Attendance' in issue:
                advice_parts.append(self.subject_strategies[subject].get('attendance', ''))
            elif any(term in issue for term in ['Performance', 'Assessment']):
                advice_parts.append(self.subject_strategies[subject].get('low_performance', ''))
            elif 'Study Habit' in issue:
                advice_parts.append(self.subject_strategies[subject].get('cramming', ''))
        
        # Remove duplicates and join
        unique_advice = list(dict.fromkeys(filter(None, advice_parts)))
        return ' '.join(unique_advice) if unique_advice else f"Apply general {subject} support strategies."

    def _compile_intervention_package(self, urgency_level: str, recommendations: List[str], 
                                      subject_advice: str) -> Dict[str, List[str]]:
        """Compile comprehensive intervention package based on urgency level."""
        package = self.intervention_resources.get(urgency_level, self.intervention_resources['Medium']).copy()
        
        # Add specific recommendations to immediate actions
        if recommendations:
            package['specific_recommendations'] = recommendations
        
        if subject_advice:
            package['subject_specific_strategies'] = [subject_advice]
            
        return package

    def _create_intervention_timeline(self, urgency_level: str, issues: List[str]) -> Dict[str, str]:
        """Create intervention timeline based on urgency and issues."""
        now = datetime.now()
        
        timeline = {}
        
        if urgency_level == 'High':
            timeline.update({
                'immediate_action_deadline': (now + timedelta(days=2)).strftime("%Y-%m-%d"),
                'first_review': (now + timedelta(weeks=1)).strftime("%Y-%m-%d"),
                'progress_check': (now + timedelta(weeks=2)).strftime("%Y-%m-%d"),
                'major_review': (now + timedelta(weeks=4)).strftime("%Y-%m-%d")
            })
        elif urgency_level == 'Medium':
            timeline.update({
                'action_deadline': (now + timedelta(weeks=1)).strftime("%Y-%m-%d"),
                'first_review': (now + timedelta(weeks=2)).strftime("%Y-%m-%d"),
                'progress_check': (now + timedelta(weeks=4)).strftime("%Y-%m-%d"),
                'major_review': (now + timedelta(weeks=8)).strftime("%Y-%m-%d")
            })
        else: # Low urgency
            timeline.update({
                'review_date': (now + timedelta(weeks=4)).strftime("%Y-%m-%d"),
                'next_assessment': (now + timedelta(weeks=8)).strftime("%Y-%m-%d")
            })
        
        return timeline

    def generate_batch_recommendations(self, student_data: pd.DataFrame, 
                                     predictions: List[str], 
                                     confidences: Optional[List[float]] = None) -> List[Dict[str, any]]:
        """
        Generate recommendations for multiple students.
        
        Args:
            student_data (pd.DataFrame): DataFrame with student records
            predictions (List[str]): List of predictions for each student
            confidences (List[float], optional): List of confidence scores
            
        Returns:
            List[Dict]: List of recommendation packages
        """
        if confidences is None:
            confidences = [None] * len(predictions)
        
        recommendations = []
        
        for idx, (_, student_record) in enumerate(student_data.iterrows()):
            if idx < len(predictions):
                rec = self.generate_recommendation(
                    student_record, 
                    predictions[idx], 
                    confidences[idx] if idx < len(confidences) else None
                )
                recommendations.append(rec)
        
        return recommendations

    def export_recommendations(self, recommendations: List[Dict[str, any]], 
                             filename: str = None) -> str:
        """
        Export recommendations to a formatted report.
        
        Args:
            recommendations (List[Dict]): List of recommendation packages
            filename (str, optional): Output filename
            
        Returns:
            str: Formatted report text
        """
        if filename is None:
            filename = f"student_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        report_lines = [
            "=" * 80,
            "STUDENT INTERVENTION RECOMMENDATIONS REPORT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "=" * 80,
            ""
        ]
        
        # Group by urgency level
        high_priority = [r for r in recommendations if r['urgency_level'] == 'High']
        medium_priority = [r for r in recommendations if r['urgency_level'] == 'Medium']
        low_priority = [r for r in recommendations if r['urgency_level'] == 'Low']
        
        for priority_group, title in [(high_priority, "HIGH PRIORITY INTERVENTIONS"), 
                                      (medium_priority, "MEDIUM PRIORITY INTERVENTIONS"),
                                      (low_priority, "LOW PRIORITY / ENRICHMENT")]:
            if priority_group:
                report_lines.extend([
                    f"\n{title}",
                    "-" * len(title),
                    ""
                ])
                
                for rec in priority_group:
                    report_lines.extend([
                        f"Student: {rec['student_name']} (ID: {rec['student_id']})",
                        f"Subject: {rec['subject']}",
                        f"Prediction: {rec['prediction']} (Confidence: {rec.get('confidence', 'N/A')})",
                        f"Issues: {', '.join(rec['primary_issues'])}",
                        "",
                        "Recommendations:",
                        *[f"  • {r}" for r in rec['recommendations']],
                        "",
                        f"Subject-Specific Advice: {rec['subject_specific_advice']}",
                        "",
                        "Timeline:",
                        *[f"  • {k.replace('_', ' ').title()}: {v}" for k, v in rec['timeline'].items()],
                        "",
                        "-" * 60,
                        ""
                    ])
        
        report_text = "\n".join(report_lines)
        
        # Write to file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report_text)
        
        return report_text

"""Meeting Minutes Generator - Convert voice transcripts to structured meeting minutes"""

import re
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class ActionItem:
    """Extracted action item"""
    description: str
    owner: Optional[str] = None
    due_date: Optional[str] = None
    priority: str = "Medium"
    confidence: str = "High"


@dataclass
class Decision:
    """Extracted decision"""
    what: str
    owner: Optional[str] = None
    context: str = ""
    status: str = "Decided"


class MeetingMinutesGenerator:
    """Convert voice transcripts to meeting minutes"""

    def __init__(self, vault_path):
        self.vault_path = vault_path

    def generate_from_transcript(self, transcript_text: str, title: str = None, date: str = None) -> Dict:
        """
        Generate meeting minutes from transcript text

        Args:
            transcript_text: Raw transcribed text from voice
            title: Meeting title (auto-generated if not provided)
            date: Meeting date (today if not provided)

        Returns:
            Dictionary with structured meeting minutes
        """
        if not transcript_text or len(transcript_text.strip()) < 10:
            return {"error": "Transcript too short"}

        date = date or datetime.now().strftime("%Y-%m-%d")
        title = title or f"Meeting - {date}"

        # Extract components
        one_liner = self._extract_one_liner(transcript_text)
        summary = self._extract_summary(transcript_text)
        decisions = self._extract_decisions(transcript_text)
        action_items = self._extract_action_items(transcript_text)
        participants = self._extract_participants(transcript_text)

        return {
            "title": title,
            "date": date,
            "one_liner": one_liner,
            "summary": summary,
            "decisions": [{"what": d.what, "owner": d.owner, "context": d.context, "status": d.status} for d in decisions],
            "action_items": [{"description": ai.description, "owner": ai.owner, "due_date": ai.due_date, "priority": ai.priority} for ai in action_items],
            "participants": participants,
            "word_count": len(transcript_text.split()),
        }

    def _extract_one_liner(self, text: str) -> str:
        """Extract key takeaway in <25 words"""
        sentences = text.split('.')
        if sentences:
            # Get first substantive sentence (not intro fluff)
            for sent in sentences:
                sent = sent.strip()
                words = sent.split()
                if 5 < len(words) < 30 and any(word.lower() not in ['um', 'uh', 'so', 'like', 'just'] for word in words):
                    return sent[:120] + ("..." if len(sent) > 120 else "")
        return text[:120] + "..." if len(text) > 120 else text

    def _extract_summary(self, text: str) -> str:
        """Extract 150-300 word summary"""
        sentences = [s.strip() for s in text.split('.') if s.strip()]

        # Keep first 5-7 substantive sentences
        summary_sentences = []
        for sent in sentences[:7]:
            words = sent.split()
            if len(words) > 3:  # Substantive sentence
                summary_sentences.append(sent)

        summary = '. '.join(summary_sentences) + '.'

        # Truncate if too long
        if len(summary) > 300:
            summary = summary[:300] + "..."

        return summary

    def _extract_decisions(self, text: str) -> List[Decision]:
        """Extract firm decisions from text"""
        decisions = []

        # Look for decision indicators
        decision_patterns = [
            r"(?:we|i|we've)\s+(?:decided|agreed|will)\s+(?:to\s+)?([^\.!\?]+)",
            r"decision:\s*([^\.!\?]+)",
            r"(?:final call|going with|approved)\s+([^\.!\?]+)",
            r"so\s+(?:we'll|we're|i'm)\s+(?:proceed|move forward)\s+(?:with\s+)?([^\.!\?]+)",
        ]

        for pattern in decision_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                what = match.group(1).strip()
                if len(what) > 5:  # Substantive decision
                    decisions.append(Decision(
                        what=what,
                        owner=self._extract_owner_context(text, match.start()),
                        status="Decided"
                    ))

        # Remove duplicates
        seen = set()
        unique = []
        for d in decisions:
            if d.what not in seen:
                seen.add(d.what)
                unique.append(d)

        return unique[:5]  # Top 5 decisions

    def _extract_action_items(self, text: str) -> List[ActionItem]:
        """Extract action items with owners and due dates"""
        items = []

        # Pattern: [Person] will/needs to [action] by [date]
        patterns = [
            r"(?:i|you|we|([a-zA-Z]+))\s+(?:will|should|need to|can you)\s+([^\.]*?)(?:\s+by\s+([^\.,]+))?[\.|\,]",
            r"action item:\s*([^\.]+?)(?:\s+by\s+([^\.,]+))?",
            r"(?:please|can you)\s+([^\.]*?)(?:\s+by\s+([^\.,]+))?",
        ]

        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                groups = match.groups()

                if len(groups) == 3:
                    owner, description, due_date = groups
                elif len(groups) == 2:
                    owner, description = groups
                    due_date = None
                else:
                    description = groups[0] if groups else None
                    owner = None
                    due_date = None

                if description and len(description.strip()) > 5:
                    items.append(ActionItem(
                        description=description.strip(),
                        owner=owner.strip() if owner else None,
                        due_date=due_date.strip() if due_date else None,
                        priority=self._estimate_priority(description)
                    ))

        # Remove duplicates
        seen = set()
        unique = []
        for item in items:
            if item.description not in seen:
                seen.add(item.description)
                unique.append(item)

        return unique[:10]  # Top 10 action items

    def _extract_participants(self, text: str) -> List[str]:
        """Extract likely participant names"""
        # Look for names mentioned (capitalized words that aren't common verbs)
        words = text.split()
        names = []

        for word in words:
            # Capitalized words that might be names
            if word[0].isupper() and len(word) > 2:
                clean = word.rstrip('.,!?;:')
                if clean not in ['The', 'We', 'It', 'So', 'As', 'Is', 'I']:
                    names.append(clean)

        # Get unique names, preserve order
        seen = set()
        unique_names = []
        for name in names:
            if name.lower() not in seen and len(name) < 15:  # Reasonable name length
                seen.add(name.lower())
                unique_names.append(name)

        return unique_names[:10]  # Top 10 participants

    def _extract_owner_context(self, text: str, position: int) -> Optional[str]:
        """Extract probable owner from context around position"""
        # Look for names mentioned in surrounding 50 characters
        context = text[max(0, position-100):position+100]
        words = context.split()

        for word in reversed(words):  # Scan backwards from decision point
            clean = word.rstrip('.,!?;:')
            if clean[0].isupper() and len(clean) > 2 and clean not in ['The', 'We', 'I']:
                return clean

        return None

    def _estimate_priority(self, description: str) -> str:
        """Estimate action item priority"""
        desc_lower = description.lower()

        high_words = ['urgent', 'asap', 'critical', 'blocking', 'immediately', 'today', 'tomorrow']
        if any(word in desc_lower for word in high_words):
            return "High"

        low_words = ['maybe', 'could', 'eventually', 'nice to have', 'consider']
        if any(word in desc_lower for word in low_words):
            return "Low"

        return "Medium"

    def format_as_markdown(self, minutes_dict: Dict) -> str:
        """Format meeting minutes as markdown"""
        md = []

        # Header
        md.append(f"# Meeting Minutes")
        md.append(f"\n**Date:** {minutes_dict['date']}")
        md.append(f"**Title:** {minutes_dict['title']}")
        md.append(f"**Word Count:** {minutes_dict['word_count']}")

        # One-liner
        if minutes_dict.get('one_liner'):
            md.append(f"\n## One-Liner\n{minutes_dict['one_liner']}")

        # Summary
        if minutes_dict.get('summary'):
            md.append(f"\n## Summary\n{minutes_dict['summary']}")

        # Decisions
        if minutes_dict.get('decisions'):
            md.append("\n## Decisions")
            for d in minutes_dict['decisions']:
                md.append(f"\n**Decision:** {d['what']}")
                if d.get('owner'):
                    md.append(f"**Owner:** {d['owner']}")
                md.append(f"**Status:** {d['status']}")

        # Action Items
        if minutes_dict.get('action_items'):
            md.append("\n## Action Items\n")
            for i, ai in enumerate(minutes_dict['action_items'], 1):
                md.append(f"{i}. {ai['description']}")
                if ai.get('owner'):
                    md.append(f"   - Owner: {ai['owner']}")
                if ai.get('due_date'):
                    md.append(f"   - Due: {ai['due_date']}")
                md.append(f"   - Priority: {ai['priority']}")

        # Participants
        if minutes_dict.get('participants'):
            md.append(f"\n## Participants\n{', '.join(minutes_dict['participants'])}")

        return '\n'.join(md)

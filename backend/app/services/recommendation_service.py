from typing import Any, Final

from app.core.questionnaire import EXPECTED_QUESTION_IDS
from app.core.scoring_config import CATEGORY_WEIGHTS, RISK_INCREASING_ANSWER
from app.services.normalization_service import QUESTION_CATEGORY_MAP

PRIORITY_ORDER: Final[dict[str, int]] = {
    "Critical": 0,
    "High": 1,
    "Medium": 2,
    "Low": 3,
}

RECOMMENDATION_CATALOG: Final[dict[str, dict[str, Any]]] = {
    "q1": {
        "rec_id": "REC-01",
        "title": "Restrict overall profile visibility",
        "concern": "A publicly visible profile allows anyone on the internet to view your account details.",
        "unknown_guidance": "Review your account privacy settings to verify whether your profile is restricted to approved connections.",
        "actions": [
            "Open your platform privacy settings and switch your profile from Public to Friends/Connections Only.",
            "Preview your profile as a non-connection to confirm what strangers can see.",
        ],
        "unknown_actions": [
            "Inspect your account privacy settings and preview your profile as a non-connection to check if it is public.",
            "If your review confirms your profile is publicly visible, restrict it to approved connections only.",
        ],
        "checklist_action": "Set profile visibility to approved connections only",
    },
    "q2": {
        "rec_id": "REC-02",
        "title": "Limit personal bio and profile details",
        "concern": "Exposed personal information on your profile can be harvested for targeted phishing or impersonation.",
        "unknown_guidance": "Check your profile 'About' or bio sections to confirm personal details are hidden from non-connections.",
        "actions": [
            "Remove unnecessary personal details from your public bio.",
            "Set individual profile fields to Friends Only or Only Me.",
        ],
        "unknown_actions": [
            "Review your profile bio and 'About' fields to verify whether non-connections can view personal details.",
            "If your review confirms personal details are exposed, restrict those fields to approved connections or Only Me.",
        ],
        "checklist_action": "Restrict personal profile fields to approved connections",
    },
    "q3": {
        "rec_id": "REC-03",
        "title": "Hide phone number and email address",
        "concern": "Publicly visible contact details increase the risk of spam, SIM-swapping, and credential-stuffing attacks.",
        "unknown_guidance": "Verify in your account contact settings that your email and phone number are not visible to the public.",
        "actions": [
            "Set phone number and email visibility to 'Only Me'.",
            "Disable contact-based profile lookup if the platform allows it.",
        ],
        "unknown_actions": [
            "Check your account contact settings to verify whether your email address or phone number is visible to others.",
            "If your review confirms contact details are visible, set their visibility to Only Me.",
        ],
        "checklist_action": "Set email and phone number visibility to Only Me",
    },
    "q4": {
        "rec_id": "REC-04",
        "title": "Reduce location sharing in posts and profile",
        "concern": "Sharing current or frequent locations can reveal your daily routines and physical whereabouts.",
        "unknown_guidance": "Check your post and device location settings to confirm whether location tags are being added automatically.",
        "actions": [
            "Turn off automatic location tagging for social media posts.",
            "Avoid posting real-time check-ins from home, work, or regularly visited places.",
        ],
        "unknown_actions": [
            "Review your recent posts and app location permissions to check whether locations are being shared.",
            "If your review confirms location exposure, disable automatic location tagging.",
        ],
        "checklist_action": "Disable automatic location tagging on posts",
    },
    "q5": {
        "rec_id": "REC-05",
        "title": "Restrict workplace and education details",
        "concern": "Public employment or school details help attackers craft convincing spear-phishing or pretexting messages.",
        "unknown_guidance": "Review your profile's work and education section to see who can view it.",
        "actions": [
            "Limit workplace and school history visibility to approved connections or Only Me.",
            "Remove specific department, job-title, or graduation-year details if not needed.",
        ],
        "unknown_actions": [
            "Inspect the work and education section of your profile to verify who can view those details.",
            "If your review confirms they are publicly visible, restrict them to approved connections or Only Me.",
        ],
        "checklist_action": "Restrict workplace and education visibility",
    },
    "q6": {
        "rec_id": "REC-06",
        "title": "Hide full date of birth",
        "concern": "Your full birth date is frequently used in identity verification and account recovery.",
        "unknown_guidance": "Check your profile birthday settings to confirm whether your birth year or full date is visible.",
        "actions": [
            "Hide your birth year or set your entire birthday visibility to Only Me.",
        ],
        "unknown_actions": [
            "Check your profile birthday settings to verify whether your full date of birth is visible to others.",
            "If your review confirms your birthday is public, hide your birth year or set visibility to Only Me.",
        ],
        "checklist_action": "Hide full date of birth from public view",
    },
    "q7": {
        "rec_id": "REC-07",
        "title": "Restrict family and relationship information",
        "concern": "Public family and relationship links can be exploited in impersonation scams.",
        "unknown_guidance": "Review your profile's family and relationship section to confirm its audience setting.",
        "actions": [
            "Set family members and relationship status visibility to Friends Only or Only Me.",
        ],
        "unknown_actions": [
            "Review your profile's family and relationship section to confirm its current audience setting.",
            "If your review confirms this information is exposed to non-connections, restrict it to Friends Only or Only Me.",
        ],
        "checklist_action": "Limit family and relationship info to approved connections",
    },
    "q8": {
        "rec_id": "REC-08",
        "title": "Set default post audience to connections only",
        "concern": "Public posts expose your activities, opinions, and photos to unintended audiences.",
        "unknown_guidance": "Check your default post audience setting to verify who can see new posts.",
        "actions": [
            "Change your default post audience from Public to Friends/Connections.",
            "Use custom audience lists for sensitive updates.",
        ],
        "unknown_actions": [
            "Check your default post audience setting to verify who can see your new posts.",
            "If your review confirms posts default to Public, change the default audience to approved connections.",
        ],
        "checklist_action": "Set default post audience to approved connections",
    },
    "q9": {
        "rec_id": "REC-09",
        "title": "Tighten friend and follower controls",
        "concern": "Unrestricted follower settings and public friend lists allow strangers to map your social network.",
        "unknown_guidance": "Review your follower and connection-list privacy settings to confirm who can follow you or view your friends.",
        "actions": [
            "Require approval for new followers or connection requests.",
            "Hide your friends/connections list from non-connections or set it to Only Me.",
        ],
        "unknown_actions": [
            "Inspect your follower and connection-list privacy settings to confirm who can follow you or view your connections.",
            "If your review confirms unrestricted access, require follower approval and hide your connections list.",
        ],
        "checklist_action": "Require follower approval and hide connections list",
    },
    "q10": {
        "rec_id": "REC-10",
        "title": "Enable tag review before posts appear",
        "concern": "Unmoderated tagging can link your profile to unwanted content or reveal your location.",
        "unknown_guidance": "Check your tagging settings to see whether tagged posts require your approval.",
        "actions": [
            "Enable 'Review tags' or 'Tag approval' so you must approve tags before they appear on your profile.",
        ],
        "unknown_actions": [
            "Check your tagging and timeline settings to verify whether tagged posts require your approval.",
            "If your review confirms tags appear without approval, enable tag review.",
        ],
        "checklist_action": "Enable tag review and approval",
    },
    "q11": {
        "rec_id": "REC-11",
        "title": "Revoke unused third-party app permissions",
        "concern": "Forgotten third-party apps may retain ongoing access to your profile data or posts.",
        "unknown_guidance": "Inspect your account's 'Apps and Websites' settings to see which third-party apps are connected.",
        "actions": [
            "Review connected third-party apps and revoke access for any you no longer use or recognize.",
        ],
        "unknown_actions": [
            "Inspect your account's 'Apps and Websites' settings to identify any connected third-party applications.",
            "If your review confirms unused or unrecognized apps have access, revoke their permissions.",
        ],
        "checklist_action": "Audit and revoke unused third-party app access",
    },
    "q12": {
        "rec_id": "REC-12",
        "title": "Strengthen account login protection",
        "concern": "Relying only on a password leaves your account vulnerable if that password is leaked.",
        "unknown_guidance": "Check your account security settings to verify what login protections are active.",
        "actions": [
            "Enable additional login protections such as passkeys or an authenticator app.",
        ],
        "unknown_actions": [
            "Review your account security settings to verify whether additional login protections beyond a password are active.",
            "If your review confirms only a password is used, enable passkeys or an authenticator app.",
        ],
        "checklist_action": "Enable additional login protection beyond a password",
    },
    "q13": {
        "rec_id": "REC-13",
        "title": "Enable multi-factor authentication (MFA)",
        "concern": "Without MFA, anyone who obtains your password can access your account.",
        "unknown_guidance": "Verify in your security settings whether multi-factor authentication is enabled.",
        "actions": [
            "Enable MFA using an authenticator app or hardware security key (preferred over SMS).",
            "Store backup recovery codes in a safe offline location.",
        ],
        "unknown_actions": [
            "Check your account security settings to confirm whether multi-factor authentication (MFA) is enabled.",
            "If your review confirms MFA is disabled, enable it using an authenticator app or security key.",
        ],
        "checklist_action": "Enable multi-factor authentication (MFA)",
    },
    "q14": {
        "rec_id": "REC-14",
        "title": "Use unique passwords for every account",
        "concern": "Reusing passwords means a data breach on one service can compromise your social media accounts.",
        "unknown_guidance": "Review whether your social media password is unique and not shared with any other site.",
        "actions": [
            "Replace reused passwords with a unique, strong passphrase for each account.",
            "Consider using a reputable password manager to generate and store unique passwords.",
        ],
        "unknown_actions": [
            "Review whether your social media password is unique and not shared with any other website or service.",
            "If your review confirms password reuse, replace it with a unique passphrase.",
        ],
        "checklist_action": "Set a unique password not reused on other services",
    },
    "q15": {
        "rec_id": "REC-15",
        "title": "Enable login and unusual-activity alerts",
        "concern": "Without login alerts, unauthorized sign-in attempts may go unnoticed.",
        "unknown_guidance": "Check your security notification settings to confirm login alerts are turned on.",
        "actions": [
            "Enable alerts for unrecognized logins via email or push notification.",
        ],
        "unknown_actions": [
            "Check your security notification settings to verify whether unrecognized login alerts are turned on.",
            "If your review confirms login alerts are disabled, enable email or push notifications.",
        ],
        "checklist_action": "Enable unrecognized login notifications",
    },
    "q16": {
        "rec_id": "REC-16",
        "title": "Verify unknown connection requests",
        "concern": "Accepting requests from strangers grants them access to your private posts and personal details.",
        "unknown_guidance": "Review your recent connections and ensure you only accept requests from people you know.",
        "actions": [
            "Decline or ignore friend/follow requests from accounts you do not recognize.",
            "Remove unfamiliar accounts from your existing connections list.",
        ],
        "unknown_actions": [
            "Review recent connection requests and identify any requests accepted without verifying the sender.",
            "If your review confirms unfamiliar accounts were accepted, remove them and verify future requests.",
        ],
        "checklist_action": "Decline unknown connection requests",
    },
    "q17": {
        "rec_id": "REC-17",
        "title": "Avoid opening unexpected links or attachments",
        "concern": "Unexpected links and attachments in messages are a common delivery method for phishing and malware.",
        "unknown_guidance": "Be cautious with unexpected links or files, even if they appear to come from a friend.",
        "actions": [
            "Do not click unexpected links or download attachments without verifying the sender through another channel.",
        ],
        "unknown_actions": [
            "Review how unexpected links and attachments in messages are checked before opening them.",
            "If your review confirms links are opened without verification, verify the sender through another channel first.",
        ],
        "checklist_action": "Verify unexpected links before clicking",
    },
    "q18": {
        "rec_id": "REC-18",
        "title": "Strip metadata before sharing photos",
        "concern": "Photos can contain embedded EXIF metadata such as GPS coordinates and device details.",
        "unknown_guidance": "Check your device camera and sharing settings to see if location metadata is embedded in photos.",
        "actions": [
            "Disable location saving in your camera app or remove EXIF metadata before uploading.",
        ],
        "unknown_actions": [
            "Check your device camera and photo-sharing settings to see whether location or EXIF metadata is embedded.",
            "If your review confirms metadata is included, disable location saving or strip EXIF data before uploading.",
        ],
        "checklist_action": "Check and strip sensitive photo metadata before sharing",
    },
    "q19": {
        "rec_id": "REC-19",
        "title": "Review and limit old public posts",
        "concern": "Older public posts may reveal personal history, locations, or details you would not share today.",
        "unknown_guidance": "Check your past posts to see if older content is still set to Public.",
        "actions": [
            "Use the platform's 'Limit Past Posts' tool or archive/delete outdated public posts.",
        ],
        "unknown_actions": [
            "Review your older timeline posts to check whether past content is still set to Public.",
            "If your review confirms old posts are publicly exposed, limit their audience or archive them.",
        ],
        "checklist_action": "Limit audience or archive old public posts",
    },
    "q20": {
        "rec_id": "REC-20",
        "title": "Avoid sharing security-question answers publicly",
        "concern": "Publicly sharing pet names, hometowns, or milestones can help attackers guess account recovery answers.",
        "unknown_guidance": "Review your recent posts for details commonly used in security questions.",
        "actions": [
            "Avoid posting answers to viral 'get to know me' quizzes or personal recovery details.",
        ],
        "unknown_actions": [
            "Review public posts for personal details that could reveal answers to common account-recovery questions.",
            "If your review confirms such details are public, remove them and avoid sharing recovery-related info.",
        ],
        "checklist_action": "Avoid sharing personal details used in security questions",
    },
}


def _determine_priority(category: str, normalized_answer: str) -> str:
    """Assign deterministic priority based on answer type and category weight."""
    if normalized_answer == "unknown":
        return "Low"
    weight = CATEGORY_WEIGHTS[category]
    if weight >= 20:
        return "Critical"
    if weight >= 15:
        return "High"
    return "Medium"


def generate_recommendations(
    normalized_assessment: dict[str, Any],
    scoring_result: dict[str, Any],
) -> dict[str, Any]:
    """Generate prioritized privacy recommendations and checklist from normalized & scored data."""
    normalized_responses = normalized_assessment.get("normalized_responses")
    if not isinstance(normalized_responses, dict):
        raise ValueError("Missing or invalid 'normalized_responses' in normalized assessment.")

    if set(normalized_responses.keys()) != EXPECTED_QUESTION_IDS:
        raise ValueError("Normalized responses must contain exactly q1-q20.")

    recommendations: list[dict[str, Any]] = []
    checklist: list[dict[str, Any]] = []

    for qid in sorted(EXPECTED_QUESTION_IDS, key=lambda x: int(x[1:])):
        ans = normalized_responses[qid]
        if ans != RISK_INCREASING_ANSWER[qid] and ans != "unknown":
            continue

        category = QUESTION_CATEGORY_MAP[qid]
        catalog_entry = RECOMMENDATION_CATALOG[qid]
        priority = _determine_priority(category, ans)
        is_unknown = ans == "unknown"

        explanation = (
            catalog_entry["unknown_guidance"]
            if is_unknown
            else catalog_entry["concern"]
        )
        actions = (
            list(catalog_entry["unknown_actions"])
            if is_unknown
            else list(catalog_entry["actions"])
        )
        checklist_action = (
            f"Verify: {catalog_entry['checklist_action']}"
            if is_unknown
            else catalog_entry["checklist_action"]
        )
        checklist_id = f"CHK-{qid.upper()}"

        recommendations.append(
            {
                "recommendation_id": catalog_entry["rec_id"],
                "question_id": qid,
                "category": category,
                "title": catalog_entry["title"],
                "explanation": explanation,
                "priority": priority,
                "actions": actions,
                "checklist_item_id": checklist_id,
            }
        )
        checklist.append(
            {
                "id": checklist_id,
                "question_id": qid,
                "category": category,
                "priority": priority,
                "action": checklist_action,
            }
        )

    recommendations.sort(key=lambda r: (PRIORITY_ORDER[r["priority"]], int(r["question_id"][1:])))
    checklist.sort(key=lambda c: (PRIORITY_ORDER[c["priority"]], int(c["question_id"][1:])))

    return {
        "assessment_id": scoring_result.get("assessment_id"),
        "overall_score": scoring_result.get("overall_score"),
        "risk_level": scoring_result.get("risk_level"),
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
        "checklist": checklist,
    }

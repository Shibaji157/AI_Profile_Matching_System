# 🤖 AI Profile Matching System

An AI-powered profile compatibility and recommendation platform that intelligently discovers the most suitable profiles based on professional information, skills, personality compatibility, location, and previous user feedback.

---

## 📌 Project Overview

The AI Profile Matching System is a hybrid artificial intelligence recommendation platform designed to solve the problem of finding compatible professional profiles.

Instead of relying only on keyword matching, the system combines multiple AI-based and rule-based signals to calculate a compatibility score between profiles.

The system analyzes:

- Professional background
- Career goals
- Technical skills
- Professional summary
- Personal information
- MBTI personality compatibility
- Location compatibility
- Previous user feedback

The resulting profiles are ranked according to their overall compatibility score.

---

# 🎯 Objectives

The major objectives of this project are:

1. Develop an intelligent profile recommendation system.
2. Use NLP-based similarity to compare professional profiles.
3. Incorporate personality compatibility using MBTI.
4. Consider geographical compatibility.
5. Generate an overall compatibility score.
6. Provide explainable AI recommendations.
7. Collect user feedback from recommendations.
8. Analyze user feedback.
9. Improve future recommendations using previous feedback.
10. Provide recommendation history through a web interface.

---

# 🧠 AI Matching Methodology

The system uses a hybrid scoring approach.

## 1. NLP Similarity

Profile information is combined into a single profile representation using:

- Profession
- Career goal
- Skills
- Professional summary
- About me

The NLP similarity engine calculates the similarity between two profile representations.

---

## 2. MBTI Compatibility

The system compares the MBTI personality types of two users.

The resulting compatibility score represents personality-level compatibility.

---

## 3. Location Compatibility

The system compares the locations of two profiles.

Current scoring:

- Same location → 100
- Different location → 50

---

## 4. Hybrid Compatibility Score

The final score is calculated using:

    Final Score =
    0.55 × NLP Score
    + 0.30 × MBTI Score
    + 0.15 × Location Score

Therefore:

| Component | Weight |
|-----------|-------:|
| NLP Similarity | 55% |
| MBTI Compatibility | 30% |
| Location Compatibility | 15% |

The profiles are then sorted according to their final compatibility score.

---

# 🔄 Recommendation Workflow

```text
User enters User ID
        ↓
React Frontend
        ↓
FastAPI Backend
        ↓
Hybrid Matching Engine
        ↓
Profile Feature Extraction
        ↓
NLP Similarity
        +
MBTI Compatibility
        +
Location Compatibility
        ↓
Final Compatibility Score
        ↓
Rank Profiles
        ↓
Top 5 Recommendations
        ↓
AI Explanation
        ↓
User Accepts / Rejects
        ↓
Feedback Stored
        ↓
Analytics
        ↓
Feedback-Based Learning
        ↓
Recommendation History
import pandas as pd
import random
from faker import Faker


fake = Faker()


mbti_types = [
    "INTJ","INTP","ENTJ","ENTP",
    "INFJ","INFP","ENFJ","ENFP",
    "ISTJ","ISFJ","ESTJ","ESFJ",
    "ISTP","ISFP","ESTP","ESFP"
]


professions = [
    "AI Engineer",
    "Data Scientist",
    "Software Developer",
    "Product Manager",
    "Research Scientist",
    "UX Designer",
    "Business Analyst",
    "Cyber Security Analyst"
]


skills = [
    "Python Machine Learning Deep Learning",
    "Java React Cloud Computing",
    "SQL Data Analytics Statistics",
    "UI UX Design Research",
    "Cyber Security Networking"
]


goals = [
    "Building innovative AI solutions",
    "Developing scalable software systems",
    "Researching advanced technologies",
    "Creating impactful products",
    "Solving real world problems using data"
]


personal_traits = [
    "I enjoy solving complex problems and collaborating with motivated teams. I value continuous learning and innovation.",
    "I like exploring new ideas, mentoring others, and working in creative environments.",
    "I am passionate about technology, teamwork, and building solutions that create social impact.",
    "I enjoy analytical thinking, research activities, and improving processes."
]


users = []


for i in range(1,101):

    profession = random.choice(professions)

    users.append({

        "user_id": f"U{i:03}",

        "name": fake.name(),

        "age": random.randint(21,40),

        "location": fake.city(),

        "profession": profession,

        "career_goal": random.choice(goals),

        "skills": random.choice(skills),

        "professional_summary":
        f"{profession} with experience in {random.choice(skills)}. Interested in {random.choice(goals)}.",

        "about_me":
        random.choice(personal_traits),

        "mbti":
        random.choice(mbti_types)

    })


df = pd.DataFrame(users)

df.to_csv("users.csv",index=False)


print("users.csv created successfully")
mbti_scores = {


    ("INTJ","ENFP"):90,
    ("ENFP","INTJ"):90,


    ("INFJ","ENFP"):85,
    ("ENFP","INFJ"):85,


    ("ENTJ","INFP"):80,
    ("INFP","ENTJ"):80,


    ("ISTJ","ESTJ"):75,
    ("ESTJ","ISTJ"):75,


    ("INTP","ENTP"):80,
    ("ENTP","INTP"):80

}



def calculate_mbti_score(type1, type2):


    if type1 == type2:
        return 70


    pair = (
        type1,
        type2
    )


    if pair in mbti_scores:
        return mbti_scores[pair]


    return 60



if __name__ == "__main__":


    score = calculate_mbti_score(
        "INTJ",
        "ENFP"
    )


    print(
        "MBTI Compatibility:",
        score
    )
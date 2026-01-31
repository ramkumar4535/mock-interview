"""
Review Generation Module

This module handles the generation of interview performance reviews using the Gemini AI model.
Updated for FastAPI - uses dependency injection instead of Flask's g object.
"""

import textwrap
from typing import List, Any


def to_markdown(text: str) -> str:
    """
    Convert text to markdown format with quote styling.
    
    Args:
        text: Raw text to convert
        
    Returns:
        Markdown formatted text
    """
    text = text.replace('•', '  *')
    return textwrap.indent(text, '> ', predicate=lambda _: True)


def gen_review(
    job_role: str,
    qns: List[str],
    ans: List[str],
    emotion_analysis: Any,
    suspiciousCount: int,
    model
) -> str:
    """
    Generate a comprehensive review of the interview performance.
    
    Args:
        job_role: The job role/title for the interview
        qns: List of interview questions
        ans: List of user's answers
        emotion_analysis: Emotion analysis data from face recognition
        suspiciousCount: Number of suspicious activities detected
        model: Gemini AI model instance (injected via FastAPI dependency)
        
    Returns:
        Formatted review text in markdown
    """
    # Build context data
    data = "Job Role: " + job_role
    data += "\nQuestion & Answers:"

    for i in range(len(qns)):
        data += "\n Qtn " + str(i + 1) + ": " + qns[i] + "\n Ans: " + ans[i]

    data += "\nEmotion Analysis:\n" + str(emotion_analysis)
    data += "\nSuspicious Activity detected " + str(suspiciousCount) + " times while giving online mock interview."

    msg = (
        f"Context = {data} \n"
        "The above context represents the data of an interviewee. "
        "Please write a 500-700 word review neatly for him/her, providing suggestions for areas of improvement based on the above context."
        "\nIMPORTANT : PLEASE FOLLOW THE BELOW RULES\n"
        "RULE 1: Write the review as if you are directly TALKING WITH HIM/HER."
        "RULE 2: Don't write anything extra, only write the review."
        "RULE 3: Dont include any main headings such as 'review', use side-headings for explaining."
        "RULE 4: If emotion analysis data is present then USE that for review also."
        "RULE 5: This review is for an interview given in an website where anyone take mock interviews,"
        "so write review based on that, but dont tell hi,thank u and all."
        "RULE 6: Dont use/assume or write fake data which is not in context for review."
        "RULE 7: If suspicious activiyt is detected more than 3 times, "
        "then also tell how to ensure things such as cameras are working proper and not to change tabs in online interviews "
        "and also tell that the interviewers might assume it as malpractice"
    )

    # Generate review using Gemini
    response = model.generate_content([msg])
    raw_text = response.text

    final_text = to_markdown(raw_text)

    return final_text
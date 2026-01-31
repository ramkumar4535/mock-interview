"""
Question Generation Module

This module handles the generation of interview questions using the Gemini AI model.
Updated for FastAPI - uses dependency injection instead of Flask's g object.
"""

import time
from typing import List, Union


def format_text(lines: List[str]) -> List[str]:
    """
    Format raw question text into a clean list of questions.
    
    Args:
        lines: Raw lines of text from AI response
        
    Returns:
        List of formatted question strings
    """
    questions = []
    question_buffer = ""

    for line in lines:
        if line.strip():
            if line.startswith(tuple(str(i) for i in range(1, 11))) and (line.rstrip().endswith("?") or line.rstrip().endswith(".")):
                if question_buffer:
                    questions.append(question_buffer.strip())
                question_buffer = line.strip() + " "
            else:
                question_buffer += line.strip() + " "

    if question_buffer:
        questions.append(question_buffer.strip())

    return questions


def get_questions(job_title: str, experience_lvl: str, call_count: int, model) -> Union[List[str], str]:
    """
    Generate interview questions using the AI model.
    
    Args:
        job_title: The job role/title for interview questions
        experience_lvl: Experience level (fresher, intermediate, experienced)
        call_count: Number of attempts made to generate questions
        model: Gemini AI model instance (injected via FastAPI dependency)
        
    Returns:
        List of question lines or error message string
    """
    try:
        # Validate job title
        check_valid_msg = (
            f"Job Title : {job_title}\n\n"
            "Please check if this is an valid or appropriate job title given for an interview or not,"
            "\nIMPORTANT : PLEASE FOLLOW THE BELOW RULES\n"
            "RULE : If not valid then only return 'invalid', DONT WRITE ANYTHING ELSE\n"
            "RULE : If valid then only return 'valid', DONT WRITE ANYTHING ELSE\n"
            "RULE : Please assume proper or appropriate spelling if any spelling mistake is present in the passed job title"
        )

        check_valid_response = model.generate_content([check_valid_msg])
        checkValid = check_valid_response.text.lower()

        keywords = ["invalid", "no", "not", "not valid", "inappropriate"]
        
        if any(keyword in checkValid for keyword in keywords):
            return "Please provide a valid job title."

        # Generate questions based on call count
        if call_count <= 3:
            msg = (
                f"Job Title: {job_title}\nExperience level: {experience_lvl}\n\n"
                "Generate 5 questions that would be asked in an interview based on the job title and experience level provided."
                "\nIMPORTANT : PLEASE FOLLOW THE BELOW RULES\n"
                "RULE : Write only the questions, DONT WRITE ANYTHING ELSE\n"
                "RULE : include question numbers in the begining of each question\n"
                "RULE : DONT WRITE ANYTHING EXTRA EXCEPT THE QUESTIONS, NOT EVEN THE TITLE"
            )
        elif call_count <= 7:
            msg = (
                f"Job Title: {job_title}\nExperience level: {experience_lvl}\n\n"
                "Generate exactly 5 questions that would be asked in an interview based on the job title and experience level provided."
                "\nIMPORTANT : PLEASE FOLLOW THE BELOW RULES\n"
                "RULE : Write only the questions, DONT WRITE ANYTHING ELSE\n"
                "RULE : include question numbers in the begining of each question\n"
                "RULE : Please Do not include any additional text other than the questions.\n"
                "RULE : DONT WRITE ANYTHING EXTRA EXCEPT THE QUESTIONS, NOT EVEN THE TITLE"
            )
        else:
            return "Something went wrong. Please try again."

        response = model.generate_content([msg])
        raw_text = response.text
        lines = raw_text.split("\n")

        # Remove unwanted text
        text_to_remove = [
            "**Disclaimer:**", "MCQs:", "**MCQs:**", "MCQ", "Note:", "Note", "NOTE:", "NOTE",
            "**Note:**", "**NOTE:**", "Disclaimer:", "Disclaimer", "DISCLAIMER", "DISCLAIMER:",
            "These MCQs are for illustrative purposes only and should not be considered accurate or up-to-date. For the most current information, please refer to reputable news sources.",
            "They also allow the interviewer to gauge the candidate's enthusiasm for the position and the company.",
            "**Job Title: developer**", "Job Title: developer"
        ]

        cleaned_lines = []
        for line in lines:
            for text in text_to_remove:
                line = line.replace(text, "")
            cleaned_lines.append(line)

        return cleaned_lines

    except Exception as e:
        print(f"Error occurred: {e}")
        return "Something went wrong, Please try again."


def generate_questions(job_title: str, experience_lvl: str, model) -> Union[List[str], str]:
    """
    Generate exactly 5 interview questions for the given job role.
    
    Args:
        job_title: The job role/title for interview questions
        experience_lvl: Experience level (fresher, intermediate, experienced)
        model: Gemini AI model instance (injected via FastAPI dependency)
        
    Returns:
        List of 5 formatted questions or error message string
    """
    no_questions = 0
    formatted_qts = []
    call_count = 1

    # Keep trying until exactly 5 questions are generated
    while no_questions != 5:
        unformatted_qts = get_questions(job_title, experience_lvl, call_count, model)
        call_count += 1

        if not isinstance(unformatted_qts, list):
            return unformatted_qts

        formatted_qts = format_text(unformatted_qts)
        no_questions = len(formatted_qts)

        if no_questions != 5:
            time.sleep(5)

    return formatted_qts

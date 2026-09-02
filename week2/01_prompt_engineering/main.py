
def main(issue):
    from groq import Groq
    from dotenv import load_dotenv
    import os

    load_dotenv()

    my_api_key=os.getenv("GROQ_API_KEY")

    if not my_api_key:
        raise ValueError("API key not found!")

    client=Groq(api_key=my_api_key)
    model="openai/gpt-oss-120b"


    prompt=f"""
    #ROLE
    You are a customer support assistant at NIC ASIA bank pvt. Ltd.

    #TASK
    You have to classify the issue in a category.

    #CONSTRAINTS
    You have to classify the issue in one of three categories namely Transaction, Technical, Account.

    #OUTPUT FORMAT
    The answer should be in one word from the category specified in constraints.
    #EXAMPLE
    I withdrew Rs. 10,000 from the ATM, but the ATM didn't give me any cash and the amount was deducted from my account. 
    Category: Transaction
    #FALLBACK
    If the issues is unrelated to any of the categories mentioned in the constraints, then the answer should be OTHER.

    This is an user complaint:
    {issue}
    """
    message={
        "role":"user",
        "content":prompt
    }
    messages=[message]

    response=client.chat.completions.create(
        model=model,
        messages=messages
    )
    print(response.choices[0].message.content)



if __name__ == "__main__":
    issue="I forgot my ATM PIN and need to reset it."
    main(issue)

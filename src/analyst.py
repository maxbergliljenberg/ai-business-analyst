
import time
from groq import RateLimitError
from src.ai import generate_sql
from src.query_executor import execute_sql


def analyse_question(question, history=None):

    start = time.perf_counter()

    if not question.strip() or len(question) > 1000:
        return {
            "status": "error",
            "message": "Invalid question length."
        }

    try:

        result = generate_sql(question, history)

        status = result.get("status")

        if status == "query":

            sql = result.get("sql")

            if not isinstance(sql, str) or len(sql) > 10000:
                raise ValueError("Invalid SQL response")

            df, truncated = execute_sql(sql)

            result["data"] = df
            result["truncated"] = truncated

        elif status in ("clarification", "unavailable"):

            result["data"] = None

        else:
            raise ValueError("Unknown response status")

        result["total_response_time"] = round(
            time.perf_counter() - start, 2
        )

        return result

    except RateLimitError:

        return {
            "status": "error",
            "message": "API usage limit reached. Try again later."
        }

    except Exception as error:

        return {
            "status": "error",
            "message": "The question could not be processed.",
            "error_type": type(error).__name__
        }


if __name__ == "__main__":

    question = input("Ask a business question: ")

    result = analyse_question(question)

    print(result["message"])

    if result["status"] == "query":

        print("\nGenerated SQL:")
        print(result["sql"])

        print("\nResult:")
        print(result["data"].to_string(index=False))

        print(
            f"\nTotal response time: "
            f"{result['total_response_time']} seconds"
        )

        if result["truncated"]:
            print("Result limited to 500 rows.")

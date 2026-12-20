
import json
from pathlib import Path

import ollama

MODEL = "llama3.2"
PRODUCTS_FILE = Path(__file__).with_name("products.json")


def get_product_price(product_name: str) -> str:
    """Look up the price of a product in rupees.

    Args:
        product_name: Name of the product, for example "arduino uno"
    """
    products = json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"))
    price = products.get(product_name.strip().lower())
    if price is None:
        return f"'{product_name}' not found. Available: {', '.join(products)}"
    return f"{product_name} costs Rs. {price}"


def main():
    question = input("Ask about a product price: ")
    messages = [
        {
            "role": "system",
            "content": (
                "Prices come from our local shop file, in Indian rupees. "
                "After the tool result, reply in one short sentence using only "
                "that price. Do not add other prices or advice."
            ),
        },
        {"role": "user", "content": question},
    ]

    # Step 1: send the question and the tool to the model
    response = ollama.chat(model=MODEL, messages=messages, tools=[get_product_price])
    messages.append(response.message)

    if not response.message.tool_calls:
        print("Answer (no tool used):", response.message.content)
        return

    for call in response.message.tool_calls:
        # Step 2: the model requests a tool
        name, args = call.function.name, call.function.arguments
        print("Model requested:", name, args)

        # Step 3: our code runs it
        if name == "get_product_price" and "product_name" in args:
            result = get_product_price(str(args["product_name"]))
        else:
            result = "Invalid tool request"
        print("Tool result:", result)

        # Step 4: send the result back
        messages.append({"role": "tool", "tool_name": name, "content": result})

    # Step 5: the model writes the final answer
    messages.append(
        {
            "role": "user",
            "content": "Now answer my original question in one short sentence using the tool result.",
        }
    )
    final = ollama.chat(model=MODEL, messages=messages)
    print("Answer:", final.message.content)


if __name__ == "__main__":
    main()
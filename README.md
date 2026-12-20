# My First Tool-Using AI

A Python script where a local AI model (llama3.2 on Ollama) calls one function,
`get_product_price`, to look up a price in `products.json`.
The prices are sample data.

## How to run

1. Install [Ollama](https://ollama.com)
2. `ollama pull llama3.2`
3. `pip install ollama`
4. `python main.py`

Example question: `What is the price of an Arduino Uno?`

## The tool-use loop

1. **Ask:** the script sends the question and the tool description to the model.
2. **Request:** the model replies with the function name and arguments. It does not run anything.
3. **Execute:** the script checks the request and runs `get_product_price`, which reads `products.json`.
4. **Return:** the result is added to the conversation and sent back.
5. **Answer:** the model writes a reply using that result.

If the model does not request a tool, the script prints its direct reply.

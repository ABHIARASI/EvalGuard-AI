"""Real RAGAS metrics, isolated optional dependency; no proxy fallback."""


async def evaluate_answer(question, answer, contexts, settings):
    if not settings.openai_api_key or not contexts or not answer:
        raise ValueError('OpenAI credentials, answer and contexts required')

    async def run():
        from ragas import SingleTurnSample
        from ragas.metrics import Faithfulness, ResponseRelevancy
        from ragas.llms import LangchainLLMWrapper
        from ragas.embeddings import LangchainEmbeddingsWrapper
        from langchain_openai import ChatOpenAI, OpenAIEmbeddings
        llm = LangchainLLMWrapper(ChatOpenAI(model=settings.eval_judge_model, api_key=settings.openai_api_key))
        embeddings = LangchainEmbeddingsWrapper(OpenAIEmbeddings(model=settings.embedding_model, api_key=settings.openai_api_key))
        sample = SingleTurnSample(user_input=question, response=answer, retrieved_contexts=contexts)
        return {'faithfulness': float(await Faithfulness(llm=llm).single_turn_ascore(sample)),
                'answer_relevancy': float(await ResponseRelevancy(llm=llm, embeddings=embeddings).single_turn_ascore(sample))}
    return await run()

# RAG: answers from documents

**First ask whether you need it.** A few short texts that rarely change? Choose the right one with a rule and give it to the model. That is cheaper and finds no wrong passage. RAG is for many or long documents.

| File | Goes to | Packages |
| --- | --- | --- |
| `rag.py` | `backend/rag.py` | `langchain-core`, `langchain-openai`, `langchain-text-splitters`, `pypdf` |

`python rag.py <folder> "Can I send something back?"` cuts the files, searches, sorts again and answers with the source.

## Lessons
| Rule | Why |
| --- | --- |
| Decide the metadata first: source, page, article, language, date | You can filter only by what was stored. A new field means building the store again |
| Cut by headings when the text has them, else 1,000 letters with 150 overlap | A passage that holds one thought is found more easily |
| Search ten, sort again, use three | In a test with five questions the order changed every time, and the right passage of one moved from place three to one |
| A reranker does the sorting in one call (for example Cohere), `best()` needs one call per passage | Take the service when you have many questions |
| Exact questions need a filter: "What does article 5 say?" | Such words carry no meaning for the search |
| Every claim has its source. Nothing found means "I don't know" | Ask one question that the documents cannot answer, and test it |
| Questions and documents use the same embedding model | Else the numbers cannot be compared |
| Check a link, a name or a number of the answer with code against the passages | The model sometimes mixes two sources |

## Where the passages live
- **In memory**, as in `rag.py`: to try it out, and for few files that are read at the start.
- **Pinecone:** for many documents, an app online, or n8n. `PineconeVectorStore` takes the place of `InMemoryVectorStore`. The size of the index must fit the embedding model. After an upload wait until the index shows all passages. Look up the free limits and regions.

Documents of a client or with names of people: ask the owner first which service may hold them.

## Done when
The same five questions, one of them without an answer in the documents, are in the golden set, and a person has read the passages behind each answer.

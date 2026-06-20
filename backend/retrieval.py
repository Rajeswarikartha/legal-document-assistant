import ollama
import chromadb



def retrieve(query,n_results=5):
    query_embeddings=[]
    results={}
    response=ollama.embeddings(model="nomic-embed-text",prompt=query)
    query_embeddings.append(response["embedding"])
    client=chromadb.PersistentClient(path="vectorstore")
    collection=client.get_collection("legal-docs")
    result=collection.query(query_embeddings=query_embeddings,n_results=n_results)
    results["documents"]=result["documents"][0]
    results["metadatas"]=result["metadatas"][0]
    results["distances"]=result["distances"][0]
    print("Distances:",results["distances"])
    return results

if __name__=="__main__":
    results = retrieve("landlord evict notice", n_results=5)
    for i,doc in enumerate(results["documents"]):
        meta=results["metadatas"][i]
        print(f"Source: {meta['source']} | Page: {meta['page']}")
        print(f"Chunk: {doc[:200]}")


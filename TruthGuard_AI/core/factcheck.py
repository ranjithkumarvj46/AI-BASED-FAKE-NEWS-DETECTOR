import os, requests

def search_fact_checks(text):
    key = os.getenv("GOOGLE_FACT_CHECK_API_KEY", "").strip()
    if not key:
        return []
    query = " ".join(text.split()[:35])
    url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    response = requests.get(url, params={"query":query,"key":key,"pageSize":5}, timeout=15)
    response.raise_for_status()
    results = []
    for claim in response.json().get("claims", []):
        for review in claim.get("claimReview", []):
            results.append({"text":claim.get("text",""),"publisher":review.get("publisher",{}).get("name",""),
                            "claimReviewDate":review.get("reviewDate",""),"url":review.get("url","#")})
    return results

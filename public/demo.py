"""Public, key-free LedgerLens workspace."""
import re
from collections import Counter
import streamlit as st
from pypdf import PdfReader

st.set_page_config(page_title="LedgerLens | Filing research",page_icon="🔎")
st.title("LedgerLens")
st.caption("FINANCIAL RESEARCH   /   Aakanksha Bhondve")
st.write("Search an annual report and inspect the evidence behind each answer.")
source="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240928.htm"
sales={"Services":[78129,85200,96169],"iPhone":[205489,200583,201183],"Mac":[40177,29357,29984],"iPad":[29292,28300,26694],"Wearables, Home and Accessories":[41241,39845,37005],"Total":[394328,383285,391035]}
a,b=st.tabs(["Apple · FY 2024","Search your document"])
with a:
    st.subheader("What changed in Apple's sales?")
    st.caption("Form 10-K · Item 7 · Fiscal years 2022–2024")
    q=st.selectbox("Explore a question",["How fast did Services grow?","Which categories lost sales?","How much did iPhone contribute?","What was the 2025 forecast?"])
    if "forecast" in q:
        st.warning("Insufficient evidence. The selected table only reports historical sales.")
    else:
        keys=["Services"] if "Services" in q else [k for k,v in sales.items() if v[2]<v[1]] if "lost" in q else ["iPhone","Total"]
        if "iPhone" in q:
            st.write(f"iPhone accounted for {sales['iPhone'][2]/sales['Total'][2]:.1%} of FY 2024 sales.")
        for col,k in zip(st.columns(len(keys)),keys):
            _,old,new=sales[k]
            col.metric(k,f"${new/1000:.2f}B",f"{new/old-1:+.1%} YoY")
        st.caption("Evidence · Net sales in USD millions")
        st.table([{"Category":k,**{str(y):f"{v:,}" for y,v in enumerate(sales[k],2022)}} for k in keys])
    st.link_button("Read the original SEC filing",source)
with b:
    st.write("Find matching passages in a public PDF or text file. Only upload nonconfidential documents.")
    f=st.file_uploader("Annual report (up to 5 MB)",type=["pdf","txt"])
    query=st.text_input("Question",placeholder="What are the supply chain risks?",max_chars=250)
    if f and f.size>5000000:
        st.error("Choose a smaller document.")
    elif f and query:
        try:
            pages=[p.extract_text() or "" for p in PdfReader(f).pages[:100]] if f.name.lower().endswith(".pdf") else [f.getvalue().decode("utf8","replace")]
            terms=set(re.findall(r"[a-z0-9]{3,}",query.lower()))-set("what where when how are the did does and for was from this that".split())
            hits=[]
            for i,page in enumerate(pages,1):
                for start in range(0,min(len(page),100000),550):
                    chunk=page[start:start+700]
                    score=len(terms.intersection(re.findall(r"[a-z0-9]+",chunk.lower())))
                    if score:hits.append((score,i,chunk))
            if not hits:st.info("No matching evidence. Try another term or a text-based PDF.")
            for score,i,chunk in sorted(hits,reverse=True)[:3]:
                st.caption(f"Page {i} · {score} matching terms")
                st.text(chunk)
        except Exception:
            st.error("Could not read this file. Try an unencrypted PDF or plain text.")
st.divider()
st.caption("Public demo · Calculated answers and keyword retrieval (first 100 pages). No external model calls.")
st.markdown("[Full Python RAG implementation · OpenAI + FAISS](https://github.com/aakanksha105/financial-insights-rag)")

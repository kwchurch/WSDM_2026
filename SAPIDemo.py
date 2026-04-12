import requests
import json
import ast
from flask import Flask, request, render_template, url_for

app = Flask(__name__, static_url_path='/static')

website = "http://recommendpapers.xyz:8080/api/"
url_paper_search = website + "paper_search?query="
url_author_search = website + "author_search?query="
url_lookup_paper = website + "lookup_paper?id="
url_lookup_author = website + "lookup_author?id="
url_lookup_citations = website + "lookup_citations?id="
url_recommend_papers = website + "recommend_papers?id="
url_recommend_authors = website + "recommend_authors?id="
url_coauthors = website + "coauthors?query="

paper_search_specter = "&method=specter"
paper_search_prone = "&method=prone"
paper_search_fields = "&get_pdfs=True&fields=title,authors,citationCount&sort_by=citationCount"
author_fields = "&fields=papers.venue,papers.citationStyles,papers.s2FieldsOfStudy,name,affiliations,homepage,authorId,citationCount,paperCount,hIndex,papers.title,papers.citationCount,papers.authors"
paper_fields ="&get_pdfs=True&fields=title,abstract,tldr,year,venue,citationCount,authors.name,authors.authorId"
citations_fields="&fields=contexts,citationCount,referenceCount,title,authors"
coauthor_fields = "&after_year=2020"
#recommend_paper_fields = "&method=ProNE&get_pdfs=True&fields=title,authors,citationCount,externalIds"
recommend_paper_fields = "&method=ProNE&get_pdfs=True&fields=title,authors,citationCount,externalIds&recommend_method=combined,s2_api"
recommend_authors_fields = "&method=ProNE&fields=title,authors,citationCount,externalIds"
sort_by = "&sort_by=citationCount"


methods = ['combined', 'specter', 'prone']

top_5 = "&limit=5"
top_25 = "&limit=25"
top_50 = "&limit=50"


def generic_query (end_point, query):
    return requests.post(end_point, data={'query': query})

@app.route('/')
def search_page():
    return render_template('index.html')

@app.route('/author_search')
def author_search():
    return render_template('search.html')

@app.route('/paper_search')
def paper_search():
    return render_template('paper_search.html')

@app.route('/paper_search_ab')
def paper_search_ab():
    return render_template('paper_search_ab.html')

@app.route('/paper_results', methods=['GET', 'POST'])
def paper_results():
    if request.method == 'POST':
        query = request.form['query']
        method = request.form['method']
    else:
        query = request.args['query']
        method = request.args['method']
    
    methods_url = []
    for m in methods:
        methods_url.append(url_paper_search+query+"&method="+m)
    my_url = url_paper_search+query+paper_search_fields
    print("paper results")
    print(my_url)
    response = requests.get(my_url,verify=False)
    results = json.loads(response.text)
    
    return render_template('paper_results.html', query=query, methods=methods_url, method_selected=method, data=results)

@app.route('/paper_results_ab', methods=['GET', 'POST'])
def paper_results_ab():
    if request.method == 'POST':
        query = request.form['query']
    else:
        query = request.args['query']
        method = request.args['method']
    
    a_url = url_paper_search+query+"&method=prone"+top_50+sort_by
    b_url = url_paper_search+query+"&method=specter"+top_50+sort_by
        
    a_response = requests.get(a_url,verify=False)
    a_results = json.loads(a_response.text)
    b_response = requests.get(b_url,verify=False)
    b_results = json.loads(b_response.text)
    a_len = len(b_results['search_results'])
    b_len = len(b_results['search_results'])
    return render_template('paper_results_ab.html', query=query, a_data=a_results, b_data=b_results, a_len=a_len, b_len=b_len)

@app.route('/paper_recommended_results', methods=['GET', 'POST'])
def paper_recommended_results():
    if request.method == 'POST':
        id = request.form['id']
    else:
        id = request.args['id']
    
    my_url = url_recommend_papers+id+top_25+recommend_paper_fields
        
    print(my_url)
    response = requests.get(my_url,verify=False)
    results = json.loads(response.text)
    
    return render_template('paper_recommended_results.html', id=id, data=results)

@app.route('/paper_citations', methods=['GET', 'POST'])
def paper_citations():
    if request.method == 'POST':
        id = request.form['id']
    else:
        id = request.args['id']
    
    print(url_lookup_citations+id+top_50+citations_fields)
    response = requests.get(url_lookup_citations+id+top_50+citations_fields,verify=False)
    results = json.loads(response.text)
    return render_template('paper_citation_results.html', id=id, data=results)
    

@app.route('/paper', methods=['GET', 'POST'])
def paper():
    if request.method == 'POST':
        id = request.form['id']
    else:
        id = request.args['id']
        
    print(url_lookup_paper+id+top_50+paper_fields)
    response = requests.get(url_lookup_paper+id+top_50+paper_fields,verify=False)
    results = json.loads(response.text)
    
    
    my_recommender_papers = url_recommend_papers 
    my_recommend_paper_fields = recommend_paper_fields

    return render_template('paper.html', id=id, data=results, rec_url=my_recommender_papers, rec_fields = my_recommend_paper_fields)

@app.route('/author', methods=['GET', 'POST'])
def author():
    my_url_recommend_authors = url_recommend_authors 
    my_recommend_authors_fields = recommend_authors_fields
    
    if request.method == 'POST':
        id = request.form['id']
    else:
        id = request.args['id']

    print(url_lookup_author+id+top_50+author_fields+sort_by)
    response = requests.get(url_lookup_author+id+top_50+author_fields+sort_by,verify=False)
    results = json.loads(response.text)
   
    return render_template('author.html', id=id, data=results)

@app.route('/author_recommended_results', methods=['GET', 'POST'])
def author_recommended_results():
    if request.method == 'POST':
        id = request.form['id']
    else:
        id = request.args['id']

    my_url = url_recommend_authors+id+top_25+recommend_authors_fields
        
    print(my_url)
    response = requests.get(my_url,verify=False)
    results = json.loads(response.text)
    
    return render_template('author_recommended_results.html', id=id, data=results)


@app.route('/coauthor_results', methods=['GET', 'POST'])
def coauthor_results():
    if request.method == 'POST':
        query = request.form['query']
    else:
        query = request.args['query']

    my_url = url_coauthors+query+coauthor_fields
        
    print(my_url)
    response = requests.get(my_url,verify=False)
    results = json.loads(response.text)
    
    return render_template('coauthor_results.html', name=query, data=results)



@app.route('/author_results', methods=['GET', 'POST'])
def author_results():
    print("here")
    if request.method == 'POST':
        query = request.form['query']
    else:
        query = request.args['query']
    
    response = requests.get(url_author_search+query+top_25,verify=False)
    results = json.loads(response.text)
    print(results)
    my_results = []
        
    for authors in results["search_results"]:
        response_a = requests.get(url_lookup_author+authors['authorId']+top_5+author_fields,verify=False)
        results_a = json.loads(response_a.text)
        my_results.append(results_a)
        
    return render_template('results.html', query=query, data=my_results)


@app.route('/test')
def test():
    return "Hello Academic Search demo"

if __name__ == '__main__':
    app.run()
# Raccourcis du projet. « make » seul affiche l'aide.
.DEFAULT_GOAL := aide
.PHONY: aide installation pipeline rapide qualite figures tests rapport article etude

PYTHON ?= python
export PYTHONPATH := $(CURDIR)/src$(if $(PYTHONPATH),:$(PYTHONPATH))
PIPELINE := $(PYTHON) -m assiette.pipeline

aide:                     ## affiche cette aide
	@grep -E '^[a-z-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	 awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-12s\033[0m %s\n", $$1, $$2}'

installation:             ## installe les dépendances
	$(PYTHON) -m pip install -r requirements.txt

pipeline:                 ## chaîne complète, du téléchargement aux figures
	$(PIPELINE)

rapide:                   ## résultats et figures depuis les tables versionnées
	$(PIPELINE) --etapes qualite resultats figures

qualite:                  ## contrôles de qualité des tables
	$(PIPELINE) --etapes qualite

figures:                  ## régénère uniquement les figures
	$(PIPELINE) --etapes figures

tests:                    ## suite de tests
	$(PYTHON) -m pytest -q

rapport:                  ## exécute le notebook de bout en bout
	jupyter nbconvert --to notebook --execute --inplace notebooks/rapport.ipynb \
	  --ExecutePreprocessor.timeout=900

etude:                    ## refait les analyses de l'article (environ 30 minutes ; télécharge ce qui manque)
	OPENBLAS_NUM_THREADS=1 $(PYTHON) -m assiette.etude

article:                  ## figures, tables, manuscrit et .docx depuis article/resultats/
	$(PYTHON) -m assiette.etude_figures
	cd article && $(PYTHON) rediger.py && $(PYTHON) verifier_chiffres.py
	cd article && for d in manuscript supplement; do pandoc $$d.md --citeproc --bibliography=references.bib -o $$d.docx || exit 1; done

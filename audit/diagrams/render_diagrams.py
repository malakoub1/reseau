"""Diagrammes reproductibles. Exécuter avec Python et Matplotlib."""
from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT=Path(__file__).resolve().parent
NAVY="#14213D"
BLUE="#2563EB"


def publish(fig,name):
    for extension in ("png","svg"):
        fig.savefig(OUT/f"{name}.{extension}",dpi=300,facecolor="white",bbox_inches="tight")
    plt.close(fig)


def graph(name,title,nodes,edges,subtitle):
    fig,ax=plt.subplots(figsize=(12,5.6))
    ax.set(xlim=(0,12),ylim=(0,5.5))
    ax.axis("off")
    ax.set_title(title,color=NAVY,size=19,weight="bold",pad=17)
    for source,target,label in edges:
        x,y,_=nodes[source]; u,v,_=nodes[target]
        ax.annotate("",(u,v),(x,y),arrowprops={"arrowstyle":"-|>","color":BLUE,"lw":1.5,
                     "patchA":p[source],"patchB":p[target],"shrinkA":4,"shrinkB":5})
        if label:
            ax.text((x+u)/2,(y+v)/2+.16,label,ha="center",size=9,color=NAVY,
                    bbox={"facecolor":"white","edgecolor":"none","pad":1.2})
    ax.text(6,.10,subtitle,ha="center",size=10,color=NAVY,wrap=True)
    publish(fig,name)


def diagram(name,title,nodes,edges,subtitle):
    global p
    p={}
    # Dessiner d’abord les boîtes afin que les flèches s’arrêtent à leur contour.
    def node(ax,key,x,y,label):
        patch=FancyBboxPatch((x-1.20,y-.36),2.40,.72,boxstyle="round,pad=.05,rounding_size=.11",
                             facecolor="#EAF1FE",edgecolor=BLUE,zorder=3)
        ax.add_patch(patch); p[key]=patch
        ax.text(x,y,textwrap.fill(label,22),ha="center",va="center",size=11,color=NAVY,zorder=4)
    # Matplotlib transmet les axes créés à la routine locale via la fabrique.
    original=plt.subplots
    def factory(*args,**kwargs):
        fig,ax=original(*args,**kwargs)
        for key,(x,y,label) in nodes.items():
            node(ax,key,x,y,label)
        return fig,ax
    plt.subplots=factory
    try:
        graph(name,title,nodes,edges,subtitle)
    finally:
        plt.subplots=original


def sequence(name,title,actors,messages):
    fig,ax=plt.subplots(figsize=(12,6))
    ax.set(xlim=(-.6,len(actors)-.4),ylim=(0,len(messages)+2.5)); ax.axis("off")
    ax.set_title(title,size=19,color=NAVY,weight="bold")
    for i,actor in enumerate(actors):
        ax.text(i,len(messages)+1.75,actor,ha="center",weight="bold",color=NAVY)
        ax.vlines(i,.4,len(messages)+1.45,linestyles="dashed",color="#B5C7E0")
    for i,(start,end,label) in enumerate(messages):
        level=len(messages)-i+.45
        ax.annotate("",(end,level),(start,level),arrowprops={"arrowstyle":"->","color":BLUE,"lw":1.5})
        ax.text((start+end)/2,level+.12,label,ha="center",size=9,color=NAVY,bbox={"facecolor":"white","edgecolor":"none"})
    publish(fig,name)


def chain(name,title,labels,subtitle):
    loc=[(1.4,3.9),(4.45,3.9),(7.5,3.9),(10.55,3.9),(10.55,1.65),(7.5,1.65),(4.45,1.65),(1.4,1.65)]
    diagram(name,title,{i:(*loc[i],v) for i,v in enumerate(labels)},
            [(i,i+1,"") for i in range(len(labels)-1)],subtitle)


chain("01_architecture_generale","Du classeur au prototype",["OAI-KPM public","Traitement hors ligne","XGBoost verrouillés","Évaluation chronologique","Artefacts persistés","Streamlit et Plotly","Décision de supervision"],"Banc expérimental et prototype local de rejeu.")
chain("02_couches","Couches du logiciel",["Données CSV et JSON","Variables causales","XGBoost","TreeSHAP","Politique de décision","Services et session","Vues et composants"],"Les résultats archivés alimentent également les vues historiques.")
diagram("03_cas_utilisation","Cas d’utilisation de l’interface",
        {"u":(1.5,3,"Analyste / jury"),"a":(5,4.4,"Explorer les KPI"),"b":(5,3,"Prédire et expliquer"),"c":(5,1.55,"Rejouer et exporter"),"d":(9.5,3,"Consulter les résultats historiques")},
        [("u",k,"") for k in "abcd"],"Usage pédagogique et inspection de mesures expérimentales.")
sequence("04_sequence_replay","Séquence UML · un tick de replay",["Fragment","ReplaySession","DecisionEngine","Boosters","Navigateur"],
         [(0,1,"tick : échéance monotone"),(1,2,"decide : rang et 21 lignes"),(2,3,"prédictions et SHAP"),(3,2,"sorties et contributions"),(2,1,"Decision et incident"),(1,0,"snapshot"),(0,4,"charge du composant"),(4,0,"publication visuelle par remplacement local")])
sequence("05_sequence_prediction","Séquence · prédiction ponctuelle",["Vue prédictive","model_service","DecisionEngine","Préparation / modèles"],
         [(0,1,"origine choisie"),(1,2,"moteur isolé et fenêtre jusqu’à t"),(2,3,"features, score si applicable, prévision"),(3,2,"sorties et contributions"),(2,1,"Decision"),(1,0,"cartes et point t+5")])
diagram("06_activite_decision","Activité du moteur",
        {0:(1.45,4.3,"Valider et prévoir"),1:(4.45,4.3,"Charge haute ?"),2:(7.5,4.3,"Score ≥ 0,40 ?"),3:(10.55,4.3,"Prévision ≥ 8 005 ?"),
         4:(1.45,1.65,"Indisponible"),5:(4.45,1.65,"Forte utilisation"),6:(7.5,1.65,"Alerte"),7:(10.55,1.65,"Vigilance ou normale")},
        [(0,1,"valide"),(0,4,"erreur"),(1,2,"non"),(1,5,"oui"),(2,3,"non"),(2,6,"oui"),(3,7,"oui / non")],
        "La disponibilité de la régression est requise. En charge haute, le classifieur ne s’applique pas.")
diagram("07_etats_operationnels","États opérationnels à chaque origine",
        {0:(1.45,3,"Nouvelle décision"),1:(5,4.5,"Surveillance normale"),2:(5,3,"Vigilance"),3:(5,1.4,"Alerte préventive"),
         4:(9.5,4.5,"Forte utilisation"),5:(9.5,1.4,"Indisponible")},
        [(0,i,"") for i in range(1,6)],"L’état est recalculé à chaque origine. Les incidents regroupent seulement les alertes contiguës.")
diagram("08_etats_lecteur","États du lecteur historique",
        {0:(1.5,3.7,"Initialisé"),1:(4.5,3.7,"Lecture"),2:(7.5,3.7,"En pause"),3:(10.5,3.7,"Terminé"),4:(4.5,1.4,"Réinitialisation")},
        [(0,1,"démarrer"),(1,2,"pause / départ"),(2,1,"reprise"),(2,3,"dernier rang"),(1,4,"reset"),(3,4,"reset"),(4,0,"vider")],
        "L’avancement manuel est accessible hors lecture. Un repère reconstruit la session et la met en pause.")
chain("09_dependances","Dépendances des modules",["streamlit_app","views","services","decision_engine","explainability","phase03_features"],"La vue historique passe aussi par data_loader et les composants graphiques.")
chain("10_causalite","Causalité temporelle",["Historique t−20 à t","Origine t","Score et point prévu","Fenêtre t+1 à t+5","Rang t+5 observé","Révélations rétrospectives"],"Les vérités futures sont exclues des entrées. Les rangs finaux restent non évaluables.")
chain("11_notifications","Journal et notifications",["Décision par rang","Alerte préventive","Ouvrir ou prolonger","Notification à l’ouverture","Clôture au changement","Journal des incidents"],"Les faux positifs sont évalués séparément après dévoilement.")
diagram("12_flux_interfaces","Sources des six interfaces",
        {"a":(1.5,4,"Mesures KPM"),"b":(1.5,2.65,"Artefacts test / XAI"),"c":(1.5,1.3,"Moteur et session"),
         "d":(6,4.5,"Command Center"),"e":(6,3.3,"Network Analytics"),"f":(6,2.1,"Predictive Intelligence"),
         "g":(10.4,4.5,"Scientific Evaluation"),"h":(10.4,3.3,"Explainable AI"),"i":(10.4,2.1,"Live Replay")},
        [("a","e",""),("a","d",""),("b","d",""),("b","g",""),("b","h",""),("b","f",""),("c","f",""),("c","i","")],
        "La sélection UI ne change ni les modèles, ni les résultats expérimentaux.")

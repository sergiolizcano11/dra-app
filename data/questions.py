"""Preguntas de francés del dragón, organizadas por curso y unidad.

Contenido propio de la app del dragón: francés escolar para ESO y
Bachillerato en España, con una progresión por cursos. Cada curso tiene
2 unidades y cada unidad 5 preguntas que mezclan vocabulaire, grammaire,
comprehension y culture.

Cómo añadir una pregunta:
1. Busca el curso en COURSES ("1ESO", "2ESO", ..., "2BACH") y la unidad
   dentro de su lista "units".
2. Copia una pregunta entera de esa unidad y pégala en la lista
   "questions" de la unidad.
3. Cambia el "id" por uno único que no exista ya en el archivo
   (por ejemplo "1eso-u1-q6" si es la sexta de esa unidad).
4. Escribe "title" (título corto en francés), "question" (en francés),
   "options" (exactamente 4 opciones) y "correct" (la posición de la
   respuesta correcta dentro de "options": 0, 1, 2 o 3).
5. Deja "xp" en 20, elige "area" entre "vocabulaire", "grammaire",
   "comprehension" o "culture", y escribe "explanation" en francés,
   empezando por 💡 y explicando la regla, no solo la respuesta.
6. Comprueba que solo una opción es correcta y que las demás, aunque
   parezcan plausibles, no puedan defenderse como válidas.

Cómo añadir una unidad: copia una unidad entera, cambia su "id"
(por ejemplo "1eso-u3"), su "title" y sus preguntas con ids nuevos.

No hace falta tocar el resto de la app: las funciones de abajo leen
COURSES y entregan las preguntas ya preparadas.
"""

# XP que se gana con el código secreto. El código en sí NO va aquí:
# se guarda en los Secrets de Streamlit, nunca en el código.
SECRET_CODE_XP = 50

COURSES = {
    "1ESO": {
        "label": "1º ESO",
        "units": [
            {
                "id": "1eso-u1",
                "title": "Unité 1 · Bonjour ! Se présenter",
                "questions": [
                    {
                        "id": "1eso-u1-q1",
                        "title": "Les salutations",
                        "question": "Comment dit-on « buenos días » en français quand on arrive le matin ?",
                        "options": ["Merci", "Au revoir", "Bonjour", "Bonne nuit"],
                        "correct": 2,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 On dit « bonjour » pour saluer le matin et pendant la journée. « Bonne nuit » se dit avant de dormir.",
                    },
                    {
                        "id": "1eso-u1-q2",
                        "title": "Le verbe être",
                        "question": "Je ___ élève au collège.",
                        "options": ["suis", "es", "est", "sommes"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Avec « je », le verbe être se conjugue « je suis ». On dit « tu es », « il est » et « nous sommes ».",
                    },
                    {
                        "id": "1eso-u1-q3",
                        "title": "Le verbe avoir",
                        "question": "Tu ___ un frère ou une sœur ?",
                        "options": ["a", "as", "avons", "avez"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Avec « tu », le verbe avoir se conjugue « tu as ». On dit « il a », « nous avons » et « vous avez ».",
                    },
                    {
                        "id": "1eso-u1-q4",
                        "title": "Une présentation",
                        "question": "« Salut ! Je m'appelle Léa, j'ai douze ans et j'habite à Lyon. » Quel âge a Léa ?",
                        "options": ["Dix ans", "Onze ans", "Treize ans", "Douze ans"],
                        "correct": 3,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Léa dit « j'ai douze ans ». Pour dire l'âge en français, on utilise le verbe avoir : j'ai + nombre + ans.",
                    },
                    {
                        "id": "1eso-u1-q5",
                        "title": "Tu ou vous ?",
                        "question": "En France, pour parler poliment à un professeur, on utilise généralement…",
                        "options": ["tu", "vous", "il", "nous"],
                        "correct": 1,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 On utilise « vous » par politesse et par respect, par exemple avec un professeur. « Tu » est réservé à la famille et aux amis.",
                    },
                ],
            },
            {
                "id": "1eso-u2",
                "title": "Unité 2 · La famille, les nombres et les couleurs",
                "questions": [
                    {
                        "id": "1eso-u2-q1",
                        "title": "La famille",
                        "question": "La mère de ma mère, c'est ma…",
                        "options": ["tante", "grand-mère", "sœur", "cousine"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 La mère de ma mère ou de mon père, c'est ma grand-mère. La sœur de ma mère, c'est ma tante.",
                    },
                    {
                        "id": "1eso-u2-q2",
                        "title": "L'article devant une voyelle",
                        "question": "Je vais à ___ école tous les jours.",
                        "options": ["la", "le", "les", "l'"],
                        "correct": 3,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Devant un nom qui commence par une voyelle, « le » et « la » deviennent « l' » : l'école, l'ami, l'arbre.",
                    },
                    {
                        "id": "1eso-u2-q3",
                        "title": "Nous avons",
                        "question": "Nous ___ un chien et deux chats à la maison.",
                        "options": ["sommes", "êtes", "avons", "ont"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Avec « nous », le verbe avoir se conjugue « nous avons ». « Nous sommes » vient du verbe être.",
                    },
                    {
                        "id": "1eso-u2-q4",
                        "title": "Le frère de Hugo",
                        "question": "« Mon frère Hugo a quinze ans. Il aime le bleu et il a un chat noir. » Quelle couleur Hugo aime-t-il ?",
                        "options": ["Le bleu", "Le rouge", "Le vert", "Le jaune"],
                        "correct": 0,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « il aime le bleu ». Le noir est la couleur du chat, pas sa couleur préférée.",
                    },
                    {
                        "id": "1eso-u2-q5",
                        "title": "Les nombres",
                        "question": "Comment dit-on « 17 » en français ?",
                        "options": ["Seize", "Dix-huit", "Dix-sept", "Sept"],
                        "correct": 2,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 17 se dit « dix-sept » : dix (10) + sept (7). Seize, c'est 16, et dix-huit, c'est 18.",
                    },
                ],
            },
        ],
    },
    "2ESO": {
        "label": "2º ESO",
        "units": [
            {
                "id": "2eso-u1",
                "title": "Unité 1 · La routine et les descriptions",
                "questions": [
                    {
                        "id": "2eso-u1-q1",
                        "title": "Le matin",
                        "question": "Quel verbe signifie « sortir du lit le matin » ?",
                        "options": ["Se coucher", "Se lever", "S'habiller", "Se doucher"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Se lever », c'est sortir du lit. Le contraire, le soir, c'est « se coucher ».",
                    },
                    {
                        "id": "2eso-u1-q2",
                        "title": "Les verbes pronominaux",
                        "question": "Le matin, je ___ lève à sept heures.",
                        "options": ["te", "se", "me", "nous"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Avec « je », le pronom du verbe pronominal est « me » : je me lève. On dit « tu te lèves » et « il se lève ».",
                    },
                    {
                        "id": "2eso-u1-q3",
                        "title": "L'accord de l'adjectif",
                        "question": "Elle est ___ et très gentille.",
                        "options": ["grand", "grande", "grands", "grandes"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 L'adjectif s'accorde avec le nom : « elle » est féminin singulier, donc « grande » avec un e, sans s.",
                    },
                    {
                        "id": "2eso-u1-q4",
                        "title": "La journée de Noah",
                        "question": "« Noah se lève à six heures et demie. Il a les cheveux courts et noirs. Il va au collège en bus. » Comment Noah va-t-il au collège ?",
                        "options": ["À pied", "À vélo", "En voiture", "En bus"],
                        "correct": 3,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « il va au collège en bus ». On utilise « en » avec les transports : en bus, en voiture, en train.",
                    },
                    {
                        "id": "2eso-u1-q5",
                        "title": "Pain au chocolat ou chocolatine ?",
                        "question": "Dans le sud-ouest de la France, comment appelle-t-on souvent le pain au chocolat ?",
                        "options": ["Un croissant", "Une brioche", "Une chocolatine", "Une baguette"],
                        "correct": 2,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 Dans le sud-ouest de la France, on dit souvent « chocolatine » au lieu de « pain au chocolat ». C'est la même viennoiserie !",
                    },
                ],
            },
            {
                "id": "2eso-u2",
                "title": "Unité 2 · À table ! Le passé composé",
                "questions": [
                    {
                        "id": "2eso-u2-q1",
                        "title": "Les boissons",
                        "question": "Laquelle de ces choses est une boisson ?",
                        "options": ["Le fromage", "L'eau", "Le pain", "La pomme"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 L'eau est une boisson : on la boit. Le fromage, le pain et la pomme sont des aliments que l'on mange.",
                    },
                    {
                        "id": "2eso-u2-q2",
                        "title": "Les partitifs",
                        "question": "Au petit-déjeuner, je mange ___ pain avec de la confiture.",
                        "options": ["de la", "des", "du", "de l'"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Pour une quantité non précisée, on utilise le partitif : « du » devant un nom masculin comme pain, « de la » devant un nom féminin.",
                    },
                    {
                        "id": "2eso-u2-q3",
                        "title": "Le passé composé",
                        "question": "Hier soir, nous ___ regardé un film en famille.",
                        "options": ["avons", "sommes", "avez", "ont"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Le passé composé de regarder se forme avec avoir : « nous avons regardé ». « Hier » indique une action terminée.",
                    },
                    {
                        "id": "2eso-u2-q4",
                        "title": "Au marché",
                        "question": "« Au marché, Sara a acheté des pommes, du fromage et des œufs. Elle n'a pas acheté de pain parce que la boulangerie était fermée. » Qu'est-ce que Sara n'a pas acheté ?",
                        "options": ["Des pommes", "Du fromage", "Du pain", "Des œufs"],
                        "correct": 2,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « elle n'a pas acheté de pain ». Après une négation, « du, de la, des » deviennent « de ».",
                    },
                    {
                        "id": "2eso-u2-q5",
                        "title": "Un repas en France",
                        "question": "Dans un repas traditionnel en France, après l'entrée, on sert généralement…",
                        "options": ["Le dessert", "Le plat principal", "Le petit-déjeuner", "Le goûter"],
                        "correct": 1,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 L'ordre classique d'un repas est : l'entrée, puis le plat principal, et enfin le dessert.",
                    },
                ],
            },
        ],
    },
    "3ESO": {
        "label": "3º ESO",
        "units": [
            {
                "id": "3eso-u1",
                "title": "Unité 1 · En ville : le futur simple et l'orientation",
                "questions": [
                    {
                        "id": "3eso-u1-q1",
                        "title": "S'orienter en ville",
                        "question": "La pharmacie est ___ la boulangerie, de l'autre côté de la rue.",
                        "options": ["près de", "en face de", "à gauche de", "loin de"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « En face de » signifie de l'autre côté, juste devant. « Près de » signifie à côté, pas loin.",
                    },
                    {
                        "id": "3eso-u1-q2",
                        "title": "Le futur d'aller",
                        "question": "Demain, je ___ au musée avec ma classe.",
                        "options": ["irai", "allais", "suis allé", "aller"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Le futur simple d'aller est irrégulier : j'irai, tu iras, il ira. « Demain » annonce une action future.",
                    },
                    {
                        "id": "3eso-u1-q3",
                        "title": "Le futur simple",
                        "question": "Nous ___ samedi prochain pour visiter la ville.",
                        "options": ["partions", "sommes partis", "partir", "partirons"],
                        "correct": 3,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Au futur simple, « nous » prend la terminaison -ons : nous partirons. « Samedi prochain » indique le futur.",
                    },
                    {
                        "id": "3eso-u1-q4",
                        "title": "Un itinéraire",
                        "question": "« Pour aller à la bibliothèque, tourne à droite après la poste, puis continue tout droit. La bibliothèque est à côté du parc. » Où est la bibliothèque ?",
                        "options": [
                            "En face de la poste",
                            "À côté du parc",
                            "Derrière la boulangerie",
                            "Loin du parc",
                        ],
                        "correct": 1,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « la bibliothèque est à côté du parc ». « Tout droit » signifie sans tourner.",
                    },
                    {
                        "id": "3eso-u1-q5",
                        "title": "Le fleuve de Paris",
                        "question": "Quel fleuve traverse Paris ?",
                        "options": ["La Loire", "Le Rhône", "La Seine", "La Garonne"],
                        "correct": 2,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 La Seine traverse Paris ; la tour Eiffel et Notre-Dame sont sur ses rives. La Loire est le plus long fleuve de France.",
                    },
                ],
            },
            {
                "id": "3eso-u2",
                "title": "Unité 2 · Hier et aujourd'hui : comparer et raconter",
                "questions": [
                    {
                        "id": "3eso-u2-q1",
                        "title": "Les connecteurs de temps",
                        "question": "Quel mot signifie « en premier lieu », au début d'un récit ?",
                        "options": ["Enfin", "Ensuite", "D'abord", "Parfois"],
                        "correct": 2,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 Pour raconter dans l'ordre, on dit : d'abord, ensuite, puis, enfin. « D'abord » annonce la première action.",
                    },
                    {
                        "id": "3eso-u2-q2",
                        "title": "Le comparatif de bon",
                        "question": "Ce film est ___ que celui de la semaine dernière.",
                        "options": ["plus bon", "meilleur", "bon que", "le plus meilleur"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Le comparatif de « bon » est irrégulier : on dit « meilleur que », jamais « plus bon ».",
                    },
                    {
                        "id": "3eso-u2-q3",
                        "title": "L'imparfait des habitudes",
                        "question": "Quand j'étais petit, je ___ souvent jouer au parc après l'école.",
                        "options": ["allais", "irai", "aller", "vais aller"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Pour une habitude dans le passé, on utilise l'imparfait : « j'allais souvent ». « Souvent » est un indice d'habitude.",
                    },
                    {
                        "id": "3eso-u2-q4",
                        "title": "Un après-midi au parc",
                        "question": "« Il faisait beau et les enfants jouaient dehors. Soudain, la pluie a commencé et ils sont rentrés à la maison. » Pourquoi les enfants sont-ils rentrés ?",
                        "options": [
                            "Parce qu'il faisait beau",
                            "Parce que l'école était fermée",
                            "Parce qu'il faisait nuit",
                            "Parce qu'il a commencé à pleuvoir",
                        ],
                        "correct": 3,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « soudain, la pluie a commencé ». L'imparfait décrit le décor, le passé composé raconte l'événement soudain.",
                    },
                    {
                        "id": "3eso-u2-q5",
                        "title": "La Fête de la musique",
                        "question": "En France, la Fête de la musique a lieu chaque année le…",
                        "options": ["21 juin", "14 juillet", "25 décembre", "1er mai"],
                        "correct": 0,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 La Fête de la musique a lieu le 21 juin, le jour de l'été : des concerts gratuits remplissent les rues. Le 14 juillet est la fête nationale.",
                    },
                ],
            },
        ],
    },
    "4ESO": {
        "label": "4º ESO",
        "units": [
            {
                "id": "4eso-u1",
                "title": "Unité 1 · Et si… ? Le conditionnel et les hypothèses",
                "questions": [
                    {
                        "id": "4eso-u1-q1",
                        "title": "Souhaiter",
                        "question": "Quel nom correspond au verbe « souhaiter » ?",
                        "options": ["Un souhait", "Un souvenir", "Un voyage", "Un métier"],
                        "correct": 0,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Souhaiter » donne le nom « un souhait ». Un souvenir, c'est ce que l'on garde en mémoire du passé.",
                    },
                    {
                        "id": "4eso-u1-q2",
                        "title": "Le conditionnel de politesse",
                        "question": "Pour demander poliment, on dit : « Je ___ un verre d'eau, s'il vous plaît. »",
                        "options": ["veux", "voudrais", "vouloir", "ai voulu"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Le conditionnel « je voudrais » est la forme polie de « je veux ». On l'utilise pour demander quelque chose avec courtoisie.",
                    },
                    {
                        "id": "4eso-u1-q3",
                        "title": "Si + présent",
                        "question": "Si tu révises ce soir, tu ___ mieux demain.",
                        "options": ["réussirais", "réussir", "réussiras", "réussissais"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Après « si + présent », la conséquence se met au futur simple : si tu révises, tu réussiras. On ne met jamais le conditionnel juste après « si ».",
                    },
                    {
                        "id": "4eso-u1-q4",
                        "title": "Un projet de week-end",
                        "question": "« Si j'ai le temps samedi, j'irai voir mon cousin. Sinon, je resterai à la maison. » Que fera-t-il s'il n'a pas le temps ?",
                        "options": [
                            "Il ira voir son cousin",
                            "Il travaillera au collège",
                            "Il voyagera en train",
                            "Il restera à la maison",
                        ],
                        "correct": 3,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 « Sinon » introduit le cas contraire : sans le temps, il restera à la maison. « Resterai » est le futur de rester.",
                    },
                    {
                        "id": "4eso-u1-q5",
                        "title": "Le français dans le monde",
                        "question": "Dans quel pays le français est-il une langue officielle ?",
                        "options": ["Le Canada", "L'Espagne", "L'Allemagne", "L'Italie"],
                        "correct": 0,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 Au Canada, le français et l'anglais sont les deux langues officielles. Le Québec est la province majoritairement francophone.",
                    },
                ],
            },
            {
                "id": "4eso-u2",
                "title": "Unité 2 · Protégeons la planète : les pronoms COD et COI",
                "questions": [
                    {
                        "id": "4eso-u2-q1",
                        "title": "Le tri des déchets",
                        "question": "Séparer le verre, le papier et le plastique pour les recycler, c'est ___ les déchets.",
                        "options": ["jeter", "trier", "brûler", "cacher"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Trier », c'est séparer les déchets par matière pour pouvoir les recycler. « Jeter », c'est les mettre à la poubelle.",
                    },
                    {
                        "id": "4eso-u2-q2",
                        "title": "Le pronom COD",
                        "question": "— Tu vois le dragon ? — Oui, je ___ vois !",
                        "options": ["lui", "leur", "le", "y"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 « Le dragon » est un COD masculin singulier : on le remplace par « le », placé avant le verbe : je le vois.",
                    },
                    {
                        "id": "4eso-u2-q3",
                        "title": "Le pronom COI",
                        "question": "Je parle à Marie tous les jours : je ___ parle après les cours.",
                        "options": ["lui", "la", "le", "les"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 « Parler à quelqu'un » demande un COI : à Marie devient « lui », pour un homme comme pour une femme, au singulier.",
                    },
                    {
                        "id": "4eso-u2-q4",
                        "title": "Économiser l'eau",
                        "question": "« Pour économiser l'eau, ferme le robinet quand tu te brosses les dents et prends des douches courtes. » Quel conseil le texte donne-t-il ?",
                        "options": [
                            "Laisser couler l'eau",
                            "Prendre de longs bains",
                            "Fermer le robinet en se brossant les dents",
                            "Arroser le jardin à midi",
                        ],
                        "correct": 2,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte conseille de fermer le robinet pendant le brossage des dents et de prendre des douches courtes pour économiser l'eau.",
                    },
                    {
                        "id": "4eso-u2-q5",
                        "title": "Le Jour de la Terre",
                        "question": "Le Jour de la Terre, consacré à la protection de la planète, a lieu chaque année le…",
                        "options": ["22 avril", "14 juillet", "1er janvier", "25 décembre"],
                        "correct": 0,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 Le Jour de la Terre a lieu le 22 avril dans de nombreux pays, avec des actions pour protéger l'environnement.",
                    },
                ],
            },
        ],
    },
    "1BACH": {
        "label": "1º Bachillerato",
        "units": [
            {
                "id": "1bach-u1",
                "title": "Unité 1 · Argumenter : le subjonctif et les connecteurs",
                "questions": [
                    {
                        "id": "1bach-u1-q1",
                        "title": "Les connecteurs d'opposition",
                        "question": "Quel connecteur exprime une opposition ?",
                        "options": ["Donc", "Cependant", "Ensuite", "Par exemple"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Cependant » oppose deux idées, comme « mais » en plus soutenu. « Donc » exprime une conséquence.",
                    },
                    {
                        "id": "1bach-u1-q2",
                        "title": "Il faut que + subjonctif",
                        "question": "Il faut que tu ___ tes devoirs avant de sortir.",
                        "options": ["fais", "feras", "faire", "fasses"],
                        "correct": 3,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Après « il faut que », on utilise le subjonctif présent : que tu fasses. Le verbe faire est irrégulier au subjonctif.",
                    },
                    {
                        "id": "1bach-u1-q3",
                        "title": "Bien que + subjonctif",
                        "question": "Bien qu'il ___ fatigué, il continue à travailler.",
                        "options": ["soit", "est", "sera", "être"],
                        "correct": 0,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 « Bien que » est toujours suivi du subjonctif : bien qu'il soit fatigué. C'est une concession, comme « aunque » en espagnol.",
                    },
                    {
                        "id": "1bach-u1-q4",
                        "title": "Les réseaux sociaux",
                        "question": "« Les réseaux sociaux permettent de rester en contact avec ses amis, mais ils peuvent aussi distraire pendant les études. Il vaut donc mieux limiter le temps que l'on y passe. » Quelle est la position de l'auteur ?",
                        "options": [
                            "Il faut les interdire complètement",
                            "Ils sont totalement inutiles",
                            "Il faut les utiliser avec modération",
                            "Ils remplacent les études",
                        ],
                        "correct": 2,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 L'auteur reconnaît un avantage, puis un inconvénient, et conclut par « limiter le temps » : c'est un usage modéré, pas une interdiction.",
                    },
                    {
                        "id": "1bach-u1-q5",
                        "title": "La francophonie",
                        "question": "Dans quel pays européen le français est-il une langue officielle ?",
                        "options": ["L'Espagne", "L'Italie", "La Belgique", "Le Portugal"],
                        "correct": 2,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 En Belgique, le français est une langue officielle, avec le néerlandais et l'allemand. On le parle surtout en Wallonie et à Bruxelles.",
                    },
                ],
            },
            {
                "id": "1bach-u2",
                "title": "Unité 2 · Récits et culture francophone : le plus-que-parfait",
                "questions": [
                    {
                        "id": "1bach-u2-q1",
                        "title": "Le passé en mémoire",
                        "question": "Quel nom désigne ce que l'on garde en mémoire d'un moment passé ?",
                        "options": ["Un souvenir", "Un avenir", "Un projet", "Un horaire"],
                        "correct": 0,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 Un souvenir, c'est la trace d'un moment passé dans la mémoire. L'avenir et les projets concernent le futur.",
                    },
                    {
                        "id": "1bach-u2-q2",
                        "title": "Le plus-que-parfait",
                        "question": "Quand je suis arrivé au cinéma, le film ___ déjà commencé.",
                        "options": ["a", "avait", "aura", "ait"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Le plus-que-parfait exprime une action antérieure à une autre action passée : imparfait de l'auxiliaire + participe passé, « avait commencé ».",
                    },
                    {
                        "id": "1bach-u2-q3",
                        "title": "Avant de partir",
                        "question": "Avant de partir en voyage, nous ___ déjà nos valises.",
                        "options": ["préparer", "préparera", "avions préparé", "préparez"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Les valises étaient prêtes avant le départ : c'est une antériorité dans le passé, donc le plus-que-parfait « nous avions préparé ».",
                    },
                    {
                        "id": "1bach-u2-q4",
                        "title": "Le dîner était prêt",
                        "question": "« Quand Léa est rentrée à la maison, son frère avait déjà préparé le dîner. » Qui avait préparé le dîner avant le retour de Léa ?",
                        "options": ["Léa", "Leur mère", "Personne", "Son frère"],
                        "correct": 3,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le plus-que-parfait « avait préparé » montre que le frère a agi avant le retour de Léa, raconté au passé composé.",
                    },
                    {
                        "id": "1bach-u2-q5",
                        "title": "Un grand auteur français",
                        "question": "Qui a écrit le roman « Les Misérables » ?",
                        "options": ["Molière", "Jules Verne", "Victor Hugo", "Gustave Flaubert"],
                        "correct": 2,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 Victor Hugo a publié « Les Misérables » en 1862. Molière est un auteur de théâtre du XVIIe siècle.",
                    },
                ],
            },
        ],
    },
    "2BACH": {
        "label": "2º Bachillerato",
        "units": [
            {
                "id": "2bach-u1",
                "title": "Unité 1 · La voix passive et le discours indirect",
                "questions": [
                    {
                        "id": "2bach-u1-q1",
                        "title": "Rapporter une information",
                        "question": "« Selon le journal, le festival aura lieu en juillet. » Que signifie « selon » ici ?",
                        "options": [
                            "Sans le journal",
                            "D'après le journal",
                            "Contre le journal",
                            "Avant le journal",
                        ],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Selon » signifie « d'après » : il indique la source de l'information, comme « según » en espagnol.",
                    },
                    {
                        "id": "2bach-u1-q2",
                        "title": "La voix passive",
                        "question": "Le pont ___ en 1900 par des ingénieurs de la région.",
                        "options": ["a construit", "construisait", "a été construit", "construire"],
                        "correct": 2,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 À la voix passive, le sujet subit l'action : être au temps voulu + participe passé accordé. Ici, « le pont a été construit ».",
                    },
                    {
                        "id": "2bach-u1-q3",
                        "title": "Le discours indirect",
                        "question": "Il dit : « Je suis prêt. » Au discours indirect : il dit qu'il ___ prêt.",
                        "options": ["était", "sera", "soit", "est"],
                        "correct": 3,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 Quand le verbe introducteur est au présent (« il dit »), le temps rapporté ne change pas : il dit qu'il est prêt.",
                    },
                    {
                        "id": "2bach-u1-q4",
                        "title": "Un nouveau gymnase",
                        "question": "« Le nouveau gymnase a été inauguré hier par le maire. Il accueillera les élèves dès lundi. » Quand les élèves pourront-ils l'utiliser ?",
                        "options": ["Hier", "Dès lundi", "L'année prochaine", "Jamais"],
                        "correct": 1,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 Le texte dit « il accueillera les élèves dès lundi ». Hier, c'est le jour de l'inauguration, pas celui de l'ouverture aux élèves.",
                    },
                    {
                        "id": "2bach-u1-q5",
                        "title": "La presse française",
                        "question": "Lequel de ces titres est un grand journal quotidien français ?",
                        "options": ["El País", "The Times", "Le Monde", "Bild"],
                        "correct": 2,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 « Le Monde » est un quotidien français fondé en 1944. El País est espagnol, The Times est britannique et Bild est allemand.",
                    },
                ],
            },
            {
                "id": "2bach-u2",
                "title": "Unité 2 · Nuances, registres et littérature",
                "questions": [
                    {
                        "id": "2bach-u2-q1",
                        "title": "Le registre familier",
                        "question": "Dans le registre familier, une « bagnole », c'est…",
                        "options": ["une maison", "une voiture", "un vélo", "un train"],
                        "correct": 1,
                        "xp": 20,
                        "area": "vocabulaire",
                        "explanation": "💡 « Bagnole » est un mot familier pour « voiture ». Dans un texte formel, on préfère le mot neutre « voiture ».",
                    },
                    {
                        "id": "2bach-u2-q2",
                        "title": "L'accord à la voix passive",
                        "question": "Les lettres ont été ___ par la secrétaire ce matin.",
                        "options": ["écrit", "écrite", "écrits", "écrites"],
                        "correct": 3,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 À la voix passive, le participe passé s'accorde avec le sujet : « les lettres » est féminin pluriel, donc « écrites ».",
                    },
                    {
                        "id": "2bach-u2-q3",
                        "title": "Le pronom relatif dont",
                        "question": "Le roman ___ je te parle depuis des semaines est enfin en librairie.",
                        "options": ["que", "dont", "où", "qui"],
                        "correct": 1,
                        "xp": 20,
                        "area": "grammaire",
                        "explanation": "💡 On dit « parler de quelque chose », donc le pronom relatif est « dont » : le roman dont je te parle.",
                    },
                    {
                        "id": "2bach-u2-q4",
                        "title": "Une phrase ironique",
                        "question": "« Quelle belle journée ! » dit-il en regardant la pluie tomber, sans parapluie et les chaussures trempées. Pourquoi sa phrase est-elle ironique ?",
                        "options": [
                            "Parce qu'il aime vraiment la pluie",
                            "Parce qu'il fait très beau",
                            "Parce que la situation est désagréable, contrairement à ses mots",
                            "Parce qu'il parle d'un autre jour",
                        ],
                        "correct": 2,
                        "xp": 20,
                        "area": "comprehension",
                        "explanation": "💡 L'ironie consiste à dire le contraire de ce que l'on pense : il pleut et il est trempé, la journée n'a donc rien de « belle ».",
                    },
                    {
                        "id": "2bach-u2-q5",
                        "title": "Un roman du XXe siècle",
                        "question": "Qui a écrit le roman « L'Étranger », publié en 1942 ?",
                        "options": ["Albert Camus", "Victor Hugo", "Molière", "Jules Verne"],
                        "correct": 0,
                        "xp": 20,
                        "area": "culture",
                        "explanation": "💡 « L'Étranger » est un roman d'Albert Camus, prix Nobel de littérature en 1957. Hugo et Verne sont des auteurs du XIXe siècle.",
                    },
                ],
            },
        ],
    },
}

DEFAULT_COURSE = "1ESO"
DEFAULT_UNIT = COURSES[DEFAULT_COURSE]["units"][0]["id"]

# Banco ampliado: 10 preguntas extra por unidad (180 en total). Se mezclan
# con las originales para que la selección diaria no repita siempre las mismas.
try:
    from data.questions_extra import EXTRA as _EXTRA
except Exception:  # pragma: no cover - import relativo en pruebas
    from questions_extra import EXTRA as _EXTRA

for _data in COURSES.values():
    for _unit in _data["units"]:
        _existing = {q["id"] for q in _unit["questions"]}
        for _question in _EXTRA.get(_unit["id"], []):
            if _question["id"] not in _existing:
                _unit["questions"].append(_question)


def course_labels():
    """Devuelve un dict {clave de curso: etiqueta visible}."""
    return {course: data["label"] for course, data in COURSES.items()}


def units_for_course(course):
    """Devuelve la lista de unidades de un curso ([] si no existe)."""
    data = COURSES.get(course)
    if data is None:
        return []
    return list(data["units"])


def get_unit(course, unit_id):
    """Devuelve la unidad pedida o la primera del curso si no existe.

    Si el curso tampoco existe, devuelve la primera unidad del curso
    por defecto, para que la app nunca se quede sin preguntas.
    """
    units = units_for_course(course) or units_for_course(DEFAULT_COURSE)
    for unit in units:
        if unit["id"] == unit_id:
            return unit
    return units[0]


def unit_questions(course, unit_id):
    """Preguntas de una unidad, como copias con "course" y "unit".

    Cada pregunta devuelta lleva dos campos extra: "course" (clave del
    curso) y "unit" (id de la unidad). Son copias: modificarlas no
    altera COURSES.
    """
    unit = get_unit(course, unit_id)
    questions = []
    for question in unit["questions"]:
        item = dict(question)
        item["options"] = list(question["options"])
        item["course"] = course if course in COURSES else DEFAULT_COURSE
        item["unit"] = unit["id"]
        questions.append(item)
    return questions


def all_questions():
    """Devuelve un dict {id de pregunta: pregunta con course y unit}."""
    result = {}
    for course, data in COURSES.items():
        for unit in data["units"]:
            for question in unit_questions(course, unit["id"]):
                result[question["id"]] = question
    return result


# Compatibilidad con el código antiguo: las misiones de siempre son las
# preguntas de la unidad por defecto.
MISSIONS = unit_questions(DEFAULT_COURSE, DEFAULT_UNIT)

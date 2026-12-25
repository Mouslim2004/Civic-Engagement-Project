import re


SUBJECT_CLASS = {
    "Gouvernance et institutions publiques": [
        "Transparence et lutte contre la corruption", "Système judiciaire et réformes juridiques", "Efficacité de l’administration publique",
        "Droits des citoyens et libertés civiles", "Processus électoraux et participation politique", "Gouvernance locale et décentralisation"
    ],
    "Éducation et connaissances": [
        "Qualité de l’école et réforme des programmes scolaires", "Enseignement supérieur et recherche", "Accès à l’éducation en milieu rural"
    ],
    "Santé et bien-être social": [
        "Accès aux soins et qualité des soins", "programmes de protection sociale et d’aide sociale",
        "inclusion des personnes en situation de handicap", "Campagne de nutrition et de santé publique"
    ],
    "Économie et emploi": [
        "Création d’emplois et emploi des jeunes", "Entrepreneuriat et innovation", "salaires équitables et droits des travailleurs",
        "Diversification économique"
    ],
    "Environnement et durabilité": [
        "Adaptation au changement climatique", "Gestion des déchets et recyclage", "Préservation de l’eau",
        "Énergies renouvelables", "Protection de la biodiversité", "Agriculture durable"
    ],
    "Infrastructures et développement urbain": [
        "Transports et mobilité", "Logement et urbanisme", "Espaces publics et parcs", "Infrastructures rurales",
        "Infrastructures numériques (internet, télécommunications)"
    ],
    "Technologie et transformation numérique": [
        "Services d’administration en ligne", "Cyber Sécurité", "Données ouvertes et outils de transparence",
        "IA et écosystèmes d’innovation", "Inclusion numérique"
    ],
    "Culture, identité et communauté": [
        "Préservation du patrimoine culturel", "Identité nationale et narration", "Initiative de renforcement de la communauté",
        "Dialogue interculturel"
    ],
    "Sécurité et sûreté": [
        "Prévention de la criminalité", "Systèmes d’intervention d’urgence", "Sécurité routière", "Sécurité aux frontières",
        "Police de proximité"
    ],
    "Égalité et justice sociale": [
        "Égalité des genres", "Autonomisation des jeunes", "Droits des minorités", "Politiques de lutte contre la discrimination"
    ],
    "Relations internationales": [
        "Diplomatie et partenariat mondial", "Politiques migratoires", "Coopération régionale", "Commerce international"
    ],
    "Enfants et famille": [
        "Protection de l’enfant", "Programmes de soutien à la parentalité", "Développement de la petite enfance",
        "Initiatives en faveur de la stabilité familiale"
    ],
    "Innovation et participation citoyennes": [
        "Budget participatif", "Assemblées citoyennes", "Consultations publiques", "Projets menés par la communauté",
        "Idées de politiques issues de la contribution collective"
    ],
    "Science, recherche et innovation": [
        "Priorités nationales en matière de recherche", "Financement scientifique", "Collaboration avec des universités"
    ],
    "Activités sportives pour les jeunes": [
        "Infrastructures sportives", "Clubs de jeunes et centres communautaires", "Programmes de développement des talents"
    ],
    "Agriculture, vie rurale et système alimentaire": [
        "Techniques agricoles modernes", "Développement rural", "Sécurité alimentaire", "Programmes de soutien aux agriculteurs"
    ]
}

category, subcategory = [], []

for key in SUBJECT_CLASS.keys():
    category.append(key)

for value in SUBJECT_CLASS.values():
    subcategory.append(value)


def define_category_subcategory(cat, subcat):
    get_category = ""
    new_subcat = ""
    for keys, values in SUBJECT_CLASS.items():
        if keys == cat.strip():
            get_category += cat
            get_subcategory = values
            break

    else:
        print("Category does not exist")
        return False

    for val in get_subcategory:
        if subcat == val:
            new_subcat += subcat
            break
    else:
        print("Subcategory does not exist")
        return False

    return True


def get_tags(description):
    tags = []
    desc_list = description.split(' ')
    pattern = re.compile(r'^#')

    for word in desc_list:
        if re.search(pattern, word) is not None:
            if word.endswith('.'):
                wd, pt = word.split('.')
                tags.append(wd)
            tags.append(word)

    return tags  # set(tags)


def search_text(text, postDB):
    result = []
    for item in postDB:
        if item.publish:
            item = dict(item)
            for k, v in item.items():
                if k == "tags":
                    for word in v:
                        ht, wd = word.split("#")
                        if word.lower().startswith(
                                text.lower()) or text.lower() == word.lower() or text.lower() == wd.lower():
                            result.append(item)
                        break
                if k in ["category", "subcategory", "title", "description"]:
                    for val in v.split():
                        if val.lower().startswith(text.lower()) or text.lower() == val.lower():
                            result.append(item)
                        break

            """for word in item.title.split():
                if word.lower().startswith(text.lower()) or text.lower() == word.lower():
                    result.append(item)

            for word in item.description.split():
                if word.lower().startswith(text.lower()) or text.lower() == word.lower():
                    result.append(item)

            for word in item.category.split():
                if word.lower().startswith(text.lower()) or text.lower() == word.lower():
                    result.append(item)

            for word in item.subcategory.split():
                if word.lower().startswith(text.lower()) or text.lower() == word.lower():
                    result.append(item)
                    
            for word in item.tags:
                ht, wd = word.split("#")
                if word.lower().startswith(text.lower()) or text.lower() == word.lower() or text.lower() == wd.lower():
                    result.append(item)
            
            """

    return result


def search_user(text, userDB):
    result = []
    for user in userDB:
        if user.username.lower().startswith(text.lower()) or \
                text.lower() == user.username.lower():
            result.append(user)

        if user.first_name.lower().startswith(text.lower()) or \
                text.lower() == user.first_name.lower():
            result.append(user)

        if user.last_name.lower().startswith(text.lower()) or \
                text.lower() == user.last_name.lower():
            result.append(user)

    return result


"""
    {
        "id": 1,
        "title": "Baz",
        "description": "An optional description for our community",
        "category": "Gouvernance et institutions publiques",
        "subcategory": "Transparence et lutte contre la corruption",
        "publish": false,
        "created_at": "2026/12/15 21:15:45",
        "updated_at": "2026/12/15 21:15:45"
    }

"""








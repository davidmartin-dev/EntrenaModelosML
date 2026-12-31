# Plusieurs établissements sur un serveur

> Traduction faite avec une IA. En cas de différence, l'[original en espagnol](../multicentro.md) fait foi.

Guide pour l'administration qui veut servir **plusieurs établissements scolaires** avec une seule installation (par exemple, un serveur partagé par les établissements d'un secteur) et pour la direction de chaque établissement. Le détail de chaque écran est dans le [panneau d'administration](administration.md#établissements).

Avec un seul établissement, rien de tout cela n'est nécessaire : la plateforme marche comme dans la 1.0 et aucun sélecteur d'établissement n'apparaît.

## Comment ça marche

- Chaque établissement a ses **comptes, groupes et projets**. Personne d'un établissement ne voit quoi que ce soit d'un autre : ni dans le tableau de bord, ni dans les listes, ni dans l'API.
- Les **élèves** entrent comme toujours, avec le nom du projet et son mot de passe. Deux établissements peuvent avoir un projet du même nom ; on entre dans celui qui a ce mot de passe.
- L'**administration** gère toute l'installation : les établissements, leurs quotas, les modules et exportateurs installés, le serveur et les sauvegardes complètes.
- La **direction** (rôle *Direction*) gère son établissement : ses enseignants, ses groupes et projets, les algorithmes et téléchargements qu'on y utilise, son expiration et ses sauvegardes. Elle n'installe rien et ne change pas les quotas.

| Qui | Ce qu'il voit et ce qu'il fait |
| --- | --- |
| Administration | Tout : établissements, quotas, modules et exportateurs, serveur, sauvegardes complètes, migration de la base de données, audit de tous les établissements |
| Direction | Son établissement : enseignants, groupes et projets, modules et exportateurs de l'établissement, expiration, sauvegardes de l'établissement, audit de l'établissement |
| Enseignant | Ses groupes et projets |
| Élèves | Son projet |

![Établissements](../img/guia/fr/93-admin-centros.webp)

## Avant de commencer

- **Un responsable du serveur.** L'administration a accès aux données de tous les établissements. Convenez par écrit de qui il s'agit, des données enregistrées et de leur durée, et relisez la page *Conditions et confidentialité* (dans `locales/paginas/terminos.es.md`) pour qu'elle dise qui est le responsable du traitement.
- **Ressources.** Il y a **une seule file d'entraînements pour tous les établissements**, par ordre d'arrivée. Un serveur de 16 Go sans GPU convient à un ou deux groupes qui entraînent en même temps. Si plusieurs établissements l'utilisent aux mêmes heures, augmente les processus d'entraînement et la mémoire (*Administration → Serveur*, profil de ressources) et fixe des quotas.
- **Espace disque.** Calcule l'espace de chaque établissement : les images et les sons prennent bien plus de place que les textes ou les nombres. Les quotas par établissement évitent que l'un remplisse le disque de tous.

## Étape par étape (administration)

1. **Renomme l'établissement qui existe déjà.** *Administration → Établissements* : le « Centro por defecto » est le tien (ou le premier à avoir utilisé la plateforme).
2. **Crée les autres établissements** dans le même onglet.
3. **Fixe les quotas** de chaque établissement (icône du disque) : espace total et quota par défaut de ses projets.
4. **Crée un compte de direction par établissement.** *Administration → Comptes et projets*, avec le rôle *Direction* et son établissement. Envoie à chaque directeur ou directrice son nom d'utilisateur et un mot de passe provisoire par un canal sûr, et demande-lui de le changer à la première connexion.
5. **Active les modules et les exportateurs** que tous vont utiliser (*Administration → Modules*). Chaque direction pourra désactiver dans son établissement ceux dont elle ne veut pas.
6. **Active la sauvegarde quotidienne complète** (*Administration → Sauvegardes*). Celles de la direction ne concernent que son établissement et ne remplacent pas celle-ci.

## Étape par étape (direction)

![Comptes et projets de l'établissement](../img/guia/fr/81-centro-cuentas.webp)

1. Connecte-toi avec ton compte et change le mot de passe (*Mon profil*).
2. **Crée les comptes de tes enseignants** dans *Mon établissement → Comptes et projets*.
3. **Choisis les algorithmes et les téléchargements** de l'établissement dans *Mon établissement → Modules et exportateurs*. Par exemple, désactive les téléchargements pour cartes si l'établissement n'en a pas.
4. **Décide de l'expiration** dans *Mon établissement → Expiration et quotas* : combien de jours sans utilisation avant d'archiver et d'effacer les projets. Si tu ne fixes rien, ce sont les jours du serveur qui valent.
5. **Télécharge une sauvegarde de l'établissement** à la fin de chaque trimestre (*Mon établissement → Sauvegardes de l'établissement*) et garde-la hors du serveur.
6. **Consulte qui a fait quoi** dans *Mon établissement → Audit* : connexions, changements, entraînements et téléchargements de ton établissement, avec des filtres par personne, groupe, activité et dates (voir [Audit](administration.md#audit)).

## Situations fréquentes

| Situation | Que faire |
| --- | --- |
| Un enseignant change d'établissement | L'administration le déplace avec *Changer le rôle ou l'établissement*. C'est possible seulement s'il n'a pas de groupes : avant, un autre enseignant de l'établissement doit les reprendre, ou il faut les archiver |
| Un établissement cesse un temps d'utiliser la plateforme | *Désactiver* l'établissement : personne n'y entre plus et rien n'est effacé. Qui essaie avec son mot de passe lit que l'établissement est désactivé |
| Un établissement passe sur son propre serveur | La direction télécharge une sauvegarde de l'établissement ; sur le nouveau serveur, vide, on la restaure avec `entrenamodelosml copia restaurar` et on crée un administrateur avec `entrenamodelosml crear-admin`. Ensuite, l'administration supprime l'établissement du serveur partagé |
| Un établissement n'a plus de place | Les nouveaux exemples sont refusés avec l'avertissement « L'espace de l'établissement est plein ». L'administration augmente le quota, ou la direction efface de vieux projets |
| La personne de la direction s'en va | L'administration donne le rôle *Direction* à un autre compte et désactive l'ancien |
| Un élève n'arrive pas à entrer avec un nom de projet qui existe dans un autre établissement | C'est normal si le mot de passe ne correspond pas : chaque établissement a ses projets. Vérifie le nom et le mot de passe avec son enseignant |

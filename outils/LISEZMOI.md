# Outils Leticonseil

`render_semaine.py contenu.json dossier_sortie` fabrique les carrousels Instagram (1080x1350) et les vidéos verticales (1080x1920) aux couleurs Leticonseil : fond bleu nuit, titres serif dorés, emblème boussole.

Pour chaque vidéo, deux fichiers sortent :
- `nom.mp4` : piste muette, pour Instagram (la musique est ajoutée depuis la bibliothèque Instagram via Metricool, son de la vidéo à 0) ;
- `nom_musique.mp4` : avec la musique originale Leticonseil (`musique_calme.m4a` ou `musique_rythme.m4a`), pour TikTok.

Styles d'un écran : kicker, title, big, body, quiet, sign, stamp.
Les visuels de chaque semaine vont dans `semaine-AAAA-MM-JJ/` (date du lundi).

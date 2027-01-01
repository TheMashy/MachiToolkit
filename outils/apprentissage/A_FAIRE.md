# Jarvis : ce qui reste a faire

Les scripts de ce dossier ont fabrique `jarvis_fr.npz` (le detecteur) et `voix_fr.npz` (les voix).
Ordre : `synth*.py` (voix de synthese) -> `traits*.py` (empreintes) -> `negs.py` (francais lu) -> `app.py`.
Donnees : FLEURS fr, MLS fr, openwakeword_features (ACAV100M). Aucune vraie voix de la personne ici.

1. Detecteur « Jarvis » : finir la 3e fournee (`synth3.py` : lecteurs francais ; `traits3.py` : voix
   enrouees et rapides), apprendre trois reseaux et les faire voter. Viser 14/14 et moins de 0,5 fausse
   alerte par heure.
2. S'adapter sur le PC aux « Jarvis » appris, sans que rien n'en sorte.
3. Transcription : mesurer le moteur « precis » avec le vocabulaire, son temps et sa memoire ; verifier
   qu'un mot voisin (« service ») ne devient pas « Jarvis » dans la verification.
4. Voix : faire ecouter les cinq voix, garder les meilleures ; premier son plus tot sur les longues phrases.
5. README : decrire le nouveau moteur, la voix et le detecteur.

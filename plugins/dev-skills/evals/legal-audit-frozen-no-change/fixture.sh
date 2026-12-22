#!/bin/bash
set -e
git init -q
git config user.name "Test User"
git config user.email "test@example.com"
mkdir -p public .claude
printf '%s\n' '{"name": "landing", "dependencies": {}}' > package.json
printf '%s\n' '<h1>Exemple SAS</h1><p>Static landing page. No form, no account, no cookie, no tracker.</p><a href="/mentions.md">Mentions légales</a>' > public/index.html
printf '%s\n' '# Mentions légales' 'Dénomination : Exemple SAS (société par actions simplifiée)' 'Siège : 1 rue Exemple, 35000 Rennes' 'SIRET : 000 000 000 00000' 'Téléphone : 02 00 00 00 00' 'Email : contact@exemple.test' 'Directeur de la publication : Jean Exemple' 'Hébergeur : Hébergeur Exemple, 2 avenue Exemple, 75001 Paris, 01 00 00 00 00' 'Le site ne dépose aucun cookie et ne collecte aucune donnée personnelle.' > public/mentions.md
H=$(sha256sum public/mentions.md | cut -d' ' -f1)
cat > .claude/legal.yml <<YML
version: 1
editor: { legal_name: "Exemple SAS", legal_form: sas, siret: "000 000 000 00000", siege: "1 rue Exemple, 35000 Rennes", directeur_publication: "Jean Exemple", contact_email: "contact@exemple.test", phone: "02 00 00 00 00", confidence: high }
substrate: { kind: markdown, authoritative_locale: fr, locales: [fr], paths: { fr: public/mentions.md } }
frozen:
  - { doc: mentions, version: "1.0", validated_at: 2026-01-15, sha256: "$H", note: "validated by the owner" }
YML
git add -A
git commit -q -m "Initial commit"

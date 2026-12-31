# Diversos centres en un servidor

> Traducció feta amb IA. Si no coincideix amb l'[original en castellà](../multicentro.md), val l'original.

Guia per a l'administració que vol donar servei a **diversos centres educatius** des d'una sola instal·lació (per exemple, un servidor compartit pels centres d'una zona) i per a la direcció de cada centre. El detall de cada pantalla és al [tauler d'administració](administration.md#centres).

Amb un sol centre no cal res d'això: la plataforma funciona com a la 1.0 i no apareix cap selector de centre.

## Com funciona

- Cada centre té els seus **comptes, grups i projectes**. Ningú d'un centre veu res d'un altre: ni al tauler, ni a les llistes, ni a l'API.
- L'**alumnat** entra igual que sempre, amb el nom del projecte i la seva contrasenya. Dos centres poden tenir un projecte amb el mateix nom; entra en el que té aquella contrasenya.
- L'**administració** gestiona tota la instal·lació: els centres, les seves quotes, els mòduls i exportadors instal·lats, el servidor i les còpies completes.
- La **direcció** (rol *Director/a*) gestiona el seu centre: els seus docents, els seus grups i projectes, quins algorismes i baixades s'hi fan servir, la seva caducitat i les seves còpies. No instal·la res ni canvia quotes.

| Qui | Què veu i què fa |
| --- | --- |
| Administració | Tot: centres, quotes, mòduls i exportadors, servidor, còpies completes, migració de la base de dades, auditoria de tots els centres |
| Direcció | El seu centre: docents, grups i projectes, mòduls i exportadors del centre, caducitat, còpies del centre, auditoria del centre |
| Docent | Els seus grups i projectes |
| Alumnat | El seu projecte |

![Centres](../img/guia/ca/93-admin-centros.webp)

## Abans de començar

- **Un responsable del servidor.** L'administració té accés a les dades de tots els centres. Acordeu per escrit qui és, quines dades es desen i durant quant de temps, i reviseu la pàgina de *Termes i privacitat* (a `locales/paginas/terminos.es.md`) perquè digui qui és el responsable del tractament.
- **Recursos.** La cua d'entrenaments és **una sola per a tots els centres**, per ordre d'arribada. Un servidor de 16 GB sense GPU atén bé un o dos grups entrenant alhora. Si diversos centres l'han de fer servir a la mateixa franja horària, apuja els treballadors i la memòria (*Administració → Servidor*, perfil de recursos) i fixa quotes.
- **Espai al disc.** Calcula l'espai de cada centre: les imatges i els sons ocupen molt més que els textos o els nombres. Les quotes per centre eviten que un ompli el disc de tots.

## Pas a pas (administració)

1. **Canvia el nom del centre que ja existeix.** *Administració → Centres*: el «Centro por defecto» és el teu (o el primer que va fer servir la plataforma).
2. **Crea els altres centres** a la mateixa pestanya.
3. **Fixa les quotes** de cada centre (icona del disc): espai total i quota per defecte dels seus projectes.
4. **Crea un compte de direcció per centre.** *Administració → Comptes i projectes*, amb rol *Director/a* i el seu centre. Envia a cada director o directora el seu usuari i una contrasenya provisional per un canal segur, i demana-li que la canviï en entrar.
5. **Habilita els mòduls i exportadors** que hagin de fer servir tots (*Administració → Mòduls*). Cada direcció podrà deshabilitar al seu centre els que no vulgui.
6. **Activa la còpia diària completa** (*Administració → Còpies*). Les còpies de la direcció són només del seu centre i no substitueixen aquesta.

## Pas a pas (direcció)

![Comptes i projectes del centre](../img/guia/ca/81-centro-cuentas.webp)

1. Entra amb el teu compte i canvia la contrasenya (*El meu perfil*).
2. **Dona d'alta els teus docents** a *El meu centre → Comptes i projectes*.
3. **Tria els algorismes i baixades** del centre a *El meu centre → Mòduls i exportadors*. Per exemple, deshabilita les baixades per a plaques si el centre no en té.
4. **Decideix la caducitat** a *El meu centre → Caducitat i quotes*: quants dies sense ús passen abans d'arxivar i d'esborrar els projectes. Si no fixes res, valen els dies del servidor.
5. **Descarrega una còpia del centre** al final de cada trimestre (*El meu centre → Còpies del centre*) i desa-la fora del servidor.
6. **Consulta qui ha fet què** a *El meu centre → Auditoria*: entrades, canvis, entrenaments i baixades del teu centre, amb filtres per persona, grup, activitat i dates (vegeu [Auditoria](administration.md#auditoria)).

## Situacions freqüents

| Situació | Què cal fer |
| --- | --- |
| Un docent canvia de centre | L'administració el mou amb *Canvia el rol o el centre*. Només es pot si no té grups: abans, que un altre docent del centre se'ls quedi o que s'arxivin |
| Un centre deixa de fer servir la plataforma un temps | *Desactivar* el centre: ningú d'allà no pot entrar i no s'esborra res. Qui ho intenta amb la seva contrasenya llegeix que el centre està deshabilitat |
| Un centre se'n va al seu propi servidor | La direcció descarrega una còpia del centre; al servidor nou, buit, es restaura amb `entrenamodelosml copia restaurar` i es crea un administrador amb `entrenamodelosml crear-admin`. Després, l'administració esborra el centre del servidor compartit |
| Un centre es queda sense espai | Els exemples nous es rebutgen amb l'avís «S'ha omplert l'espai del centre». L'administració apuja la quota, o la direcció esborra projectes vells |
| Se'n va la persona de la direcció | L'administració nomena un altre compte *Director/a* i desactiva l'anterior |
| Un alumne no pot entrar amb un nom de projecte que existeix en un altre centre | És normal si la contrasenya no coincideix: cada centre té els seus projectes. Comprova el nom i la contrasenya amb el seu docent |

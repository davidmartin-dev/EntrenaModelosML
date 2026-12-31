# Varios centros nun servidor

> Tradución feita con IA. Se non coincide co [orixinal en castelán](../multicentro.md), vale o orixinal.

Guía para a administración que quere dar servizo a **varios centros educativos** desde unha soa instalación (por exemplo, un servidor compartido polos centros dunha zona) e para a dirección de cada centro. O detalle de cada pantalla está no [panel de administración](administration.md#centros).

Cun só centro non fai falta nada disto: a plataforma funciona como na 1.0 e non aparece ningún selector de centro.

## Como funciona

- Cada centro ten as súas **contas, grupos e proxectos**. Ninguén dun centro ve nada doutro: nin no panel, nin nas listas, nin na API.
- O **alumnado** entra igual que sempre, co nome do proxecto e o seu contrasinal. Dous centros poden ter un proxecto co mesmo nome; entra no que ten ese contrasinal.
- A **administración** xestiona toda a instalación: os centros, as súas cotas, os módulos e exportadores instalados, o servidor e as copias completas.
- A **dirección** (rol *Director/a*) xestiona o seu centro: os seus docentes, os seus grupos e proxectos, que algoritmos e descargas se usan nel, a súa caducidade e as súas copias. Non instala nada nin cambia cotas.

| Quen | Que ve e que fai |
| --- | --- |
| Administración | Todo: centros, cotas, módulos e exportadores, servidor, copias completas, migración da base de datos, auditoría de todos os centros |
| Dirección | O seu centro: docentes, grupos e proxectos, módulos e exportadores do centro, caducidade, copias do centro, auditoría do centro |
| Docente | Os seus grupos e proxectos |
| Alumnado | O seu proxecto |

![Centros](../img/guia/gl/93-admin-centros.webp)

## Antes de empezar

- **Un responsable do servidor.** A administración ten acceso aos datos de todos os centros. Acordade por escrito quen é, que datos se gardan e durante canto tempo, e revisade a páxina de *Termos e privacidade* (en `locales/paginas/terminos.es.md`) para que diga quen é o responsable do tratamento.
- **Recursos.** A cola de adestramentos é **unha soa para todos os centros**, por orde de chegada. Un servidor de 16 GB sen GPU atende ben a un ou dous grupos adestrando á vez. Se varios centros o van usar na mesma franxa horaria, sube os traballadores e a memoria (*Administración → Servidor*, perfil de recursos) e fixa cotas.
- **Espazo no disco.** Calcula o espazo de cada centro: as imaxes e os sons ocupan moito máis ca os textos ou os números. As cotas por centro evitan que un encha o disco de todos.

## Paso a paso (administración)

1. **Cambia o nome do centro que xa existe.** *Administración → Centros*: o «Centro por defecto» é o teu (ou o primeiro que usou a plataforma).
2. **Crea os demais centros** na mesma lapela.
3. **Fixa as cotas** de cada centro (icona do disco): espazo total e cota por defecto dos seus proxectos.
4. **Crea unha conta de dirección por centro.** *Administración → Contas e proxectos*, con rol *Director/a* e o seu centro. Envía a cada director ou directora o seu usuario e un contrasinal provisional por unha canle segura, e pídelle que o cambie ao entrar.
5. **Habilita os módulos e exportadores** que vaian usar todos (*Administración → Módulos*). Cada dirección poderá deshabilitar no seu centro os que non queira.
6. **Activa a copia diaria completa** (*Administración → Copias*). As copias da dirección son só do seu centro e non substitúen a esta.

## Paso a paso (dirección)

![Contas e proxectos do centro](../img/guia/gl/81-centro-cuentas.webp)

1. Entra coa túa conta e cambia o contrasinal (*O meu perfil*).
2. **Dá de alta os teus docentes** en *O meu centro → Contas e proxectos*.
3. **Elixe os algoritmos e descargas** do centro en *O meu centro → Módulos e exportadores*. Por exemplo, deshabilita as descargas para placas se o centro non ten.
4. **Decide a caducidade** en *O meu centro → Caducidade e cotas*: cantos días sen uso pasan antes de arquivar e de borrar os proxectos. Se non fixas nada, valen os días do servidor.
5. **Descarga unha copia do centro** ao final de cada trimestre (*O meu centro → Copias do centro*) e gárdaa fóra do servidor.
6. **Consulta quen fixo que** en *O meu centro → Auditoría*: entradas, cambios, adestramentos e descargas do teu centro, con filtros por persoa, grupo, actividade e datas (ver [Auditoría](administration.md#auditoría)).

## Situacións frecuentes

| Situación | Que facer |
| --- | --- |
| Un docente cambia de centro | A administración móveo con *Cambiar o rol ou o centro*. Só se pode se non ten grupos: antes, que outro docente do centro quede con eles ou que se arquiven |
| Un centro deixa de usar a plataforma un tempo | *Desactivar* o centro: ninguén del pode entrar e non se borra nada. Quen o intenta co seu contrasinal le que o centro está deshabilitado |
| Un centro vai ao seu propio servidor | A dirección descarga unha copia do centro; no servidor novo, baleiro, restáurase con `entrenamodelosml copia restaurar` e créase un administrador con `entrenamodelosml crear-admin`. Despois, a administración borra o centro do servidor compartido |
| Un centro queda sen espazo | Os exemplos novos rexéitanse co aviso «Encheuse o espazo do centro». A administración sube a cota, ou a dirección borra proxectos vellos |
| Vai a persoa da dirección | A administración nomea outra conta *Director/a* e desactiva a anterior |
| Un alumno non pode entrar cun nome de proxecto que existe noutro centro | É normal se o contrasinal non coincide: cada centro ten os seus proxectos. Comproba o nome e o contrasinal co seu docente |

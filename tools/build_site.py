#!/usr/bin/env python3
"""Builds the static site (English at /, Portuguese at /pt/) from one template.

Run from the repo root:  python3 tools/build_site.py            (mirror at /digitalslate/, this repo)
                         python3 tools/build_site.py --root-site --out ../gameslate-blip.github.io   (the main site, domain root)
Both builds are identical except for the 404 page and the sitemap; canonical URLs always point at the domain root.
Legal text lives in content/legal/<app>-<privacy|terms>.html (English only, kept as written).
Everything else is defined below. The generated HTML is committed; GitHub Pages serves it as is.
"""
import argparse, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://gameslate-blip.github.io"   # canonical home of the site: the domain root
OUT = ROOT                                    # where pages are written (set in main)
PREFIX = "/digitalslate"                      # path the build is served from (used by 404.html only)
EMAIL = "digitalslate@tuta.com"

# --- apps -------------------------------------------------------------------------------
APPS = {
    "gameslate": dict(
        name=("Game", "Slate"), accent="#b7f36b", shots=["gameslate-1", "gameslate-3", "gameslate-4", "gameslate-5"],
        en=dict(kind="PC games", tagline="Find your next great game.",
                blurb="Discover PC games with player activity, reviews and Linux compatibility context, all in one place.",
                hero="Find your next<br><em>great game.</em>", eyebrow="A better way to explore PC games",
                lead="GameSlate brings useful game-discovery information together, helping you explore PC games, player activity, reviews and Linux compatibility.",
                feats=[("Discover", "Explore games", "Search games and browse featured categories, details and similar titles using Steam Store data."),
                       ("Community", "Player activity & reviews", "Player counts and review summaries from the Steam Web API, plus feeds and trends from SteamData.dev."),
                       ("Linux", "Compatibility context", "Linux compatibility summaries and community reports provided by ProtonDB.")],
                note="GameSlate does not require an account. Favorites are stored locally on your device. Developed by Digital Slate Database; not affiliated with Valve Corporation, ProtonDB or SteamData.dev. Steam is a trademark of Valve Corporation."),
        pt=dict(kind="Jogos de PC", tagline="Encontre seu próximo grande jogo.",
                blurb="Descubra jogos de PC com atividade de jogadores, avaliações e contexto de compatibilidade com Linux, tudo em um só lugar.",
                hero="Encontre seu próximo<br><em>grande jogo.</em>", eyebrow="Um jeito melhor de explorar jogos de PC",
                lead="O GameSlate reúne informações úteis para descobrir jogos, ajudando você a explorar jogos de PC, atividade de jogadores, avaliações e compatibilidade com Linux.",
                feats=[("Descobrir", "Explore jogos", "Pesquise jogos e navegue por categorias, detalhes e títulos parecidos, usando dados da loja Steam."),
                       ("Comunidade", "Atividade e avaliações", "Número de jogadores e resumos de avaliações da API web da Steam, além de tendências do SteamData.dev."),
                       ("Linux", "Contexto de compatibilidade", "Resumos de compatibilidade com Linux e relatos da comunidade, fornecidos pelo ProtonDB.")],
                note="O GameSlate não exige conta. Os favoritos ficam salvos no seu aparelho. Desenvolvido pela Digital Slate Database; sem afiliação com a Valve Corporation, o ProtonDB ou o SteamData.dev. Steam é marca da Valve Corporation."),
    ),
    "bookslate": dict(
        name=("Book", "Slate"), accent="#f3c46b", shots=["bookslate-1", "bookslate-3", "bookslate-4"],
        en=dict(kind="Books", tagline="Read 15. Get 3 great ones.",
                blurb="Tell it up to 15 books you've read and get 3 suggestions for what to read next. English and Portuguese.",
                hero="Read 15.<br>Get <em>3 great ones.</em>", eyebrow="Book suggestions, simplified",
                lead="Tell BookSlate up to 15 books you've read and it suggests 3 you'll probably love next. Available in English and Portuguese.",
                feats=[("1 · Add", "Your books", "Search and add up to 15 books you've read."),
                       ("2 · Match", "Smart suggestions", "BookSlate looks at the subjects and popularity of what you read to find books you haven't."),
                       ("3 · Discover", "3 picks", "Get three focused suggestions, plus a Home tab with categories, trending and new releases.")],
                note="BookSlate does not require an account. Book data and covers come from <a href=\"https://openlibrary.org\" target=\"_blank\" rel=\"noopener\">Open Library</a>. BookSlate is independent and not affiliated with Open Library or the Internet Archive."),
        pt=dict(kind="Livros", tagline="Leu 15? Receba 3 ótimos.",
                blurb="Diga até 15 livros que você leu e receba 3 sugestões do que ler em seguida. Em português e inglês.",
                hero="Leu 15.<br>Receba <em>3 ótimos.</em>", eyebrow="Sugestões de livros, sem complicação",
                lead="Diga ao BookSlate até 15 livros que você já leu e ele sugere 3 que você provavelmente vai adorar. Disponível em português e inglês.",
                feats=[("1 · Adicione", "Seus livros", "Pesquise e adicione até 15 livros que você leu."),
                       ("2 · Combine", "Sugestões inteligentes", "O BookSlate analisa os assuntos e a popularidade do que você leu para achar livros que você ainda não leu."),
                       ("3 · Descubra", "3 escolhas", "Receba três sugestões objetivas, além de uma aba Início com categorias, livros em alta e lançamentos.")],
                note="O BookSlate não exige conta. Os dados e as capas dos livros vêm do <a href=\"https://openlibrary.org\" target=\"_blank\" rel=\"noopener\">Open Library</a>. O BookSlate é independente e não é afiliado ao Open Library nem ao Internet Archive."),
    ),
    "stringslate": dict(
        name=("String", "Slate"), accent="#66c0f4", shots=["stringslate-1", "stringslate-2", "stringslate-3", "stringslate-4"],
        pt_shots=["stringslate-pt-1", "stringslate-pt-2", "stringslate-pt-3", "stringslate-pt-4"],
        en=dict(kind="Guitar", tagline="Tune it. Set it up. Play.",
                blurb="A guitar tuner and step-by-step setup guides for acoustic and electric guitar, with an intonation helper. English and Portuguese.",
                hero="Tune it.<br>Set it up. <em>Play.</em>", eyebrow="Guitar tuner and setup guides",
                lead="A tuner and step-by-step setup guides for acoustic and electric guitar. Available in English and Portuguese, in portrait and landscape.",
                feats=[("1 · Tune", "A tuner that listens", "Nine tunings, an adjustable A4 reference, automatic string detection and a note you can play to tune by ear."),
                       ("2 · Set up", "Illustrated guides", "Strings, neck relief, string action, nut, intonation and pickup height, with typical values, tools and safety warnings."),
                       ("3 · Check", "Intonation helper", "Play the open string, then the 12th fret. StringSlate tells you how many cents off you are and which way to move the saddle.")],
                note="StringSlate does not require an account. The microphone is used only while the tuner is on screen; the sound is analysed on your phone and is never recorded or sent anywhere. Setup values are typical references; follow your guitar maker's specifications and take the guitar to a technician if you are unsure."),
        pt=dict(kind="Guitarra e violão", tagline="Afine. Regule. Toque.",
                blurb="Afinador e guias de regulagem passo a passo para violão e guitarra, com assistente de oitavação. Em português e inglês.",
                hero="Afine.<br>Regule. <em>Toque.</em>", eyebrow="Afinador e guias de regulagem",
                lead="Um afinador e guias de regulagem passo a passo para violão e guitarra. Disponível em português e inglês, em retrato e em paisagem.",
                feats=[("1 · Afine", "Um afinador que escuta", "Nove afinações, referência de A4 ajustável, detecção automática da corda e uma nota para tocar e afinar de ouvido."),
                       ("2 · Regule", "Guias ilustrados", "Cordas, curvatura do braço, altura das cordas, pestana, oitavação e altura dos captadores, com valores típicos, ferramentas e avisos de segurança."),
                       ("3 · Confira", "Assistente de oitavação", "Toque a corda solta e depois o 12º traste. O StringSlate diz quantos cents você está fora e para que lado mover o selim.")],
                note="O StringSlate não exige conta. O microfone só é usado enquanto o afinador está na tela; o som é analisado no seu celular e nunca é gravado nem enviado. Os valores de regulagem são referências típicas; siga as especificações do fabricante e leve o instrumento a um técnico se tiver dúvida."),
    ),
    "jamslate": dict(
        name=("Jam", "Slate"), accent="#9bcb3b", shots=["jamslate-1", "jamslate-2", "jamslate-3", "jamslate-4"],
        pt_shots=["jamslate-pt-1", "jamslate-pt-2", "jamslate-pt-3", "jamslate-pt-4"],
        en=dict(kind="Music", tagline="Hear a song. Find its chords. Play along.",
                blurb="Find the key, tempo and chords of any song from the phone's own sound, the microphone or an audio file, then play along with a live band in the same key. English and Portuguese.",
                hero="What key is<br><em>that song in?</em>", eyebrow="Find a song's key and chords, then play along",
                lead="Let JamSlate listen to a song and it shows its key, tempo and chord progression, measured on your phone. Then a live band (drums, bass, piano and organ) plays along with you, even with the song's own chords. Available in English and Portuguese.",
                feats=[("1 · Listen", "Phone audio, microphone or a file", "Play the song in another app and JamSlate captures what the phone plays (Android 10 and newer), hold the phone near a speaker, or open an audio file. The sound is analysed on your phone and never saved or uploaded."),
                       ("2 · Find", "Key, tempo and chords", "The key (with the next most likely keys one tap away), the tempo and the chord progression, for example A | E | F#m | D = I V vi IV. Listening is a <strong>beta</strong> feature: it can miss the key or chords, especially with real recordings, but it can still give you an idea to play from. Check it by ear and correct what you need."),
                       ("3 · Play along", "A band in the same key", "One tap and the band plays the song's own chords, or pick a style: twelve-bar blues, pop, rock, waltz, jazz and modes. Change the tempo while it plays, tap it to match a song, and mute or mix each instrument.")],
                note="JamSlate does not require an account, and the band plays fully offline. The microphone is used only while you press Listen, and Phone audio only after you agree in Android's capture screen (Android words it as &ldquo;share your screen&rdquo;: JamSlate takes only the sound, never the screen). The optional search by name uses <a href=\"https://musicbrainz.org\" target=\"_blank\" rel=\"noopener\">MusicBrainz</a> and <a href=\"https://acousticbrainz.org\" target=\"_blank\" rel=\"noopener\">AcousticBrainz</a>; its tempos and keys are estimates. Sounds: MuseScore_General (MIT) played by FluidSynth (LGPL-2.1). JamSlate is independent and not affiliated with either of them or with any artist; it does not play any recording."),
        pt=dict(kind="Música", tagline="Ouça uma música. Descubra os acordes. Toque junto.",
                blurb="Descubra o tom, o andamento e os acordes de qualquer música pelo som do próprio celular, pelo microfone ou por um arquivo de áudio, e toque junto com uma banda ao vivo no mesmo tom. Em português e inglês.",
                hero="Em que tom está<br><em>essa música?</em>", eyebrow="Descubra o tom e os acordes de uma música e toque junto",
                lead="Deixe o JamSlate ouvir uma música e ele mostra o tom, o andamento e a progressão de acordes, medidos no seu celular. Depois uma banda ao vivo (bateria, baixo, piano e órgão) toca junto com você, até com os acordes da própria música. Disponível em português e inglês.",
                feats=[("1 · Ouça", "Áudio do celular, microfone ou arquivo", "Toque a música em outro app e o JamSlate captura o que o celular toca (Android 10 ou mais novo), deixe o celular perto de uma caixa de som, ou abra um arquivo de áudio. O som é analisado no seu celular e nunca é salvo nem enviado."),
                       ("2 · Descubra", "Tom, andamento e acordes", "O tom (com os outros tons mais prováveis a um toque), o andamento e a progressão de acordes, por exemplo A | E | F#m | D = I V vi IV. Ouvir é uma função <strong>beta</strong>: pode errar o tom ou os acordes, principalmente com gravações reais, mas ainda pode te dar uma ideia para tocar. Confira de ouvido e corrija o que precisar."),
                       ("3 · Toque junto", "Uma banda no mesmo tom", "Um toque e a banda toca os acordes da própria música, ou escolha um estilo: blues de 12 compassos, pop, rock, valsa, jazz e modos. Mude o andamento enquanto toca, marque o andamento de uma música, e silencie ou mixe cada instrumento.")],
                note="O JamSlate não exige conta, e a banda toca totalmente offline. O microfone só é usado enquanto você toca em Ouvir, e o Áudio do celular só depois de você concordar na tela de captura do Android (o Android escreve &ldquo;compartilhar a tela&rdquo;: o JamSlate captura só o som, nunca a tela). A busca opcional pelo nome usa o <a href=\"https://musicbrainz.org\" target=\"_blank\" rel=\"noopener\">MusicBrainz</a> e o <a href=\"https://acousticbrainz.org\" target=\"_blank\" rel=\"noopener\">AcousticBrainz</a>; os andamentos e tons são estimativas. Sons: MuseScore_General (MIT) tocado pelo FluidSynth (LGPL-2.1). O JamSlate é independente e não é afiliado a eles nem a nenhum artista; ele não toca nenhuma gravação."),
    ),
    "songslate": dict(
        name=("Song", "Slate"), accent="#ff9e7a", shots=["songslate-1", "songslate-2", "songslate-3", "songslate-4"],
        pt_shots=["songslate-pt-1", "songslate-pt-2", "songslate-pt-3", "songslate-pt-4"],
        en=dict(kind="Music", tagline="Write it. Play it. Record it.",
                blurb="A songwriter's notebook with a band: type chords and words, hear them played, record your voice or guitar on top, and share the result. English and Portuguese.",
                hero="Write it. Play it.<br><em>Record it.</em>", eyebrow="A songwriter's notebook with a band",
                lead="Type your chords and words, press Play, and drums, bass and piano play your song with a live feel. Then record your voice or your guitar over it and share the result. Available in English and Portuguese.",
                feats=[("1 · Write", "Chords above the words", "Intro, verse, chorus, bridge and more. Every chord line is checked as you type, and you can transpose the whole song a semitone at a time."),
                       ("2 · Play", "A band that follows your song", "Louder in the chorus, gentler in the verse. See the current chord, a visual metronome and the line you are on; tap a line to jump there or loop a section."),
                       ("3 · Record", "Takes, mix and share", "Record as many takes as you like over the band, line them up, mix band, voice and reverb, and send the song as an audio file or the chord sheet as a PDF.")],
                note="SongSlate does not require an account. Your songs and recordings stay on your phone; nothing is uploaded unless you choose to share a file. The microphone is used only while you record. Sounds: MuseScore_General (MIT) played by FluidSynth (LGPL-2.1); <a href=\"../assets/jamslate-fluidsynth/\">source and licences</a>. SongSlate is independent."),
        pt=dict(kind="Música", tagline="Escreva. Toque. Grave.",
                blurb="Um caderno de compositor com banda: digite acordes e letra, ouça tocando, grave sua voz ou violão por cima e compartilhe o resultado. Em português e inglês.",
                hero="Escreva. Toque.<br><em>Grave.</em>", eyebrow="Um caderno de compositor com banda",
                lead="Digite seus acordes e a letra, aperte Tocar, e bateria, baixo e piano tocam a sua música com pegada ao vivo. Depois grave sua voz ou seu violão por cima e compartilhe o resultado. Disponível em português e inglês.",
                feats=[("1 · Escreva", "Acordes sobre a letra", "Intro, verso, refrão, ponte e mais. Cada linha de acordes é conferida enquanto você digita, e você pode transpor a música inteira um semitom por vez."),
                       ("2 · Toque", "Uma banda que segue a sua música", "Mais forte no refrão, mais suave no verso. Veja o acorde atual, um metrônomo visual e a linha em que você está; toque numa linha para ir até ela ou repita uma parte."),
                       ("3 · Grave", "Versões, mixagem e compartilhar", "Grave quantas versões quiser por cima da banda, ajuste o tempo, mixe banda, voz e reverb e envie a música em áudio ou a cifra em PDF.")],
                note="O SongSlate não exige conta. Suas músicas e gravações ficam no seu celular; nada é enviado, a menos que você escolha compartilhar um arquivo. O microfone só é usado enquanto você grava. Sons: MuseScore_General (MIT) tocado pelo FluidSynth (LGPL-2.1); <a href=\"../../assets/jamslate-fluidsynth/\">código-fonte e licenças</a>. O SongSlate é independente."),
    ),
    "trackslate": dict(
        name=("Track", "Slate"), accent="#b49cff", shots=["trackslate-1", "trackslate-2", "trackslate-3", "trackslate-4"],
        pt_shots=["trackslate-pt-1", "trackslate-pt-2", "trackslate-pt-3", "trackslate-pt-4"],
        en=dict(kind="Music", tagline="Split a song into its instruments.",
                blurb="Split an audio file into vocals, drums, bass and everything else, right on your phone, then mute, solo and mix the parts to practise along. English and Portuguese.",
                hero="Split a song<br><em>into its instruments.</em>", eyebrow="Separate vocals, drums and bass on your phone",
                lead="Pick an audio file and TrackSlate separates the vocals, drums, bass and everything else with a neural network that runs on your phone: no upload, no account. Then mute an instrument to play its part yourself, or solo one to learn it. Available in English and Portuguese.",
                feats=[("1 · Pick", "An audio file", "MP3, M4A, FLAC, WAV and more, from your files or shared from another app. A song can take a few minutes, and the work goes on in the background."),
                       ("2 · Separate", "Four tracks", "Vocals, drums, bass and other (guitars, keys, strings…), made on your phone. It is not perfect: a little of one instrument can stay in another."),
                       ("3 · Practise", "Mute, solo and mix", "Turn an instrument down or off to play its part yourself, or solo it to learn it. Save the mix you hear or the four tracks as WAV files.")],
                note="TrackSlate does not require an account, and your songs never leave your phone. Use it only with music you own or have permission to use, such as your own recordings or licensed tracks, and don't share tracks separated from music you don't have rights to. Separation uses Spleeter by Deezer (its 4- and 5-stem models, MIT licence), run by ONNX Runtime (MIT). TrackSlate is independent and not affiliated with them or with any artist; it does not provide or download any music."),
        pt=dict(kind="Música", tagline="Separe uma música em seus instrumentos.",
                blurb="Separe um arquivo de áudio em vocais, bateria, baixo e todo o resto, no próprio celular, e depois silencie, ouça em solo e mixe as partes para praticar junto. Em português e inglês.",
                hero="Separe uma música<br><em>em seus instrumentos.</em>", eyebrow="Separe vocais, bateria e baixo no seu celular",
                lead="Escolha um arquivo de áudio e o TrackSlate separa os vocais, a bateria, o baixo e todo o resto com uma rede neural que roda no seu celular: sem envio, sem conta. Depois silencie um instrumento para tocar a parte dele você mesmo, ou ouça um em solo para aprendê-lo. Disponível em português e inglês.",
                feats=[("1 · Escolha", "Um arquivo de áudio", "MP3, M4A, FLAC, WAV e outros, dos seus arquivos ou compartilhados de outro app. Uma música pode levar alguns minutos, e o trabalho continua em segundo plano."),
                       ("2 · Separe", "Quatro faixas", "Vocais, bateria, baixo e outros (guitarras, teclas, cordas…), feitos no seu celular. Não é perfeito: um pouco de um instrumento pode ficar em outro."),
                       ("3 · Pratique", "Silenciar, solo e mixar", "Abaixe ou desligue um instrumento para tocar a parte dele você mesmo, ou ouça-o em solo para aprender. Salve a mistura que você ouve ou as quatro faixas em WAV.")],
                note="O TrackSlate não exige conta, e suas músicas nunca saem do seu celular. Use-o apenas com músicas que são suas ou que você tem permissão para usar, como suas próprias gravações ou faixas licenciadas, e não compartilhe faixas separadas de músicas sobre as quais você não tem direitos. A separação usa o Spleeter da Deezer (os modelos de 4 e 5 faixas, licença MIT), rodando no ONNX Runtime (MIT). O TrackSlate é independente e não é afiliado a eles nem a nenhum artista; ele não fornece nem baixa nenhuma música."),
    ),
    "celestar": dict(
        name=("Cele", "Star"), accent="#7cc4f2", shots=["celestar-1", "celestar-2", "celestar-3", "celestar-4"],
        pt_shots=["celestar-pt-1", "celestar-pt-2", "celestar-pt-3", "celestar-pt-4"],
        en=dict(kind="Sky and stars", tagline="The sky tonight, and what it means.",
                blurb="What is in the sky today, where to find it, and what tradition says about it: planets, Moon, stars, your birth chart and the sky of the day you were born. Portuguese and English.",
                hero="The sky tonight,<br><em>and what it means.</em>", eyebrow="Astronomy meets astrology",
                lead="CeleStar shows what is in the sky from your city and what astrology says about it, side by side: every planet in its zodiac sign and in the real constellation behind it. Look at a live star map, point your phone at the sky, build your birth chart and travel back to the sky of the day you were born. Available in Portuguese and English. Coming soon to Google Play.",
                feats=[("1 · Today", "A fresh sky every day", "Moon phase and sign, the Sun, the planets with their rise and set times, and a new line of reflection and an astronomy fact each day, for years without an update."),
                       ("2 · Look", "Star map, Free view and Camera", "A map with daylight and night skies, a time slider to travel through hours and days, a Free view that follows where your phone points, and a Camera view that draws constellations over the live picture."),
                       ("3 · Yours", "Birth chart and birth sky", "Sun, Moon and rising sign, planets in houses, aspects and today's transits, plus the sky as it looked on the day and place you were born.")],
                note="CeleStar does not require an account and works without an internet connection. Your birth data stays on your phone. The camera is used only to show the live picture behind the star map: nothing is recorded, stored or sent. Astrology is tradition and entertainment, not science or prediction; the astronomy is real. Calculations use <a href=\"https://github.com/cosinekitty/astronomy\" target=\"_blank\" rel=\"noopener\">Astronomy Engine</a> (MIT), stars and constellation lines come from d3-celestial by Olaf Frohn (BSD-3, based on the Hipparcos catalogue) and city data from <a href=\"https://www.geonames.org\" target=\"_blank\" rel=\"noopener\">GeoNames</a> (CC BY 4.0)."),
        pt=dict(kind="Céu e estrelas", tagline="O céu desta noite, e o que ele significa.",
                blurb="O que há no céu hoje, onde achar e o que a tradição diz sobre isso: planetas, Lua, estrelas, seu mapa astral e o céu do dia em que você nasceu. Em português e inglês.",
                hero="O céu desta noite,<br><em>e o que ele significa.</em>", eyebrow="Astronomia encontra astrologia",
                lead="O CeleStar mostra o que há no céu da sua cidade e o que a astrologia diz sobre isso, lado a lado: cada planeta no seu signo e na constelação real que está atrás dele. Veja um mapa estelar ao vivo, aponte o celular para o céu, monte seu mapa astral e viaje no tempo até o céu do dia em que você nasceu. Disponível em português e inglês. Em breve no Google Play.",
                feats=[("1 · Hoje", "Um céu novo todo dia", "Fase e signo da Lua, o Sol, os planetas com horários de nascer e pôr, e todo dia uma nova frase de reflexão e um fato de astronomia, por anos sem precisar de atualização."),
                       ("2 · Olhe", "Mapa estelar, Vista Livre e Câmera", "Um mapa com céu de dia e de noite, um controle de tempo para viajar por horas e dias, uma Vista Livre que acompanha para onde o celular aponta e uma Câmera que desenha as constelações sobre a imagem ao vivo."),
                       ("3 · Seu", "Mapa astral e céu do nascimento", "Sol, Lua e ascendente, planetas nas casas, aspectos e trânsitos de hoje, além do céu como estava no dia e no lugar em que você nasceu.")],
                note="O CeleStar não exige conta e funciona sem internet. Seus dados de nascimento ficam no seu celular. A câmera só serve para mostrar a imagem ao vivo atrás do mapa estelar: nada é gravado, guardado ou enviado. A astrologia é tradição e entretenimento, não ciência nem previsão; a astronomia é real. Os cálculos usam o <a href=\"https://github.com/cosinekitty/astronomy\" target=\"_blank\" rel=\"noopener\">Astronomy Engine</a> (MIT), as estrelas e linhas de constelações vêm do d3-celestial de Olaf Frohn (BSD-3, baseado no catálogo Hipparcos) e os dados de cidades do <a href=\"https://www.geonames.org\" target=\"_blank\" rel=\"noopener\">GeoNames</a> (CC BY 4.0)."),
    ),
    "pedalslate": dict(
        name=("Pedal", "Slate"), accent="#f3c46b", shots=["pedalslate-1", "pedalslate-2", "pedalslate-3", "pedalslate-4"],
        pt_shots=["pedalslate-pt-1", "pedalslate-pt-2", "pedalslate-pt-3", "pedalslate-pt-4"],
        en=dict(kind="Pedalboard planner", tagline="Plan your pedalboard.",
                blurb="Pick your pedals and a style: get a suggested signal chain, board size and power supply. For guitar and bass, in English and Portuguese.",
                hero="Plan your<br><em>pedalboard.</em>", eyebrow="Signal chain, board size and power",
                lead="Pick the pedals you own or plan to buy and a style of music. PedalSlate suggests the order to plug them in, the size of board they need and the kind of power supply. For guitar and bass. Available in English and Portuguese. Coming soon to Google Play.",
                feats=[("1 · Pick", "About 500 pedals", "Search by brand, model or type, including Brazilian makers, or add a pedal by hand."),
                       ("2 · Order", "A chain for your style", "Nine styles for guitar and bass, an optional amp FX loop, and alternatives worth trying, each with a short reason."),
                       ("3 · Build", "Board size and power", "An approximate board size, the outputs and current your supply needs, and a plan you can share as text.")],
                note="PedalSlate does not require an account and works without an internet connection. Your boards stay on your phone. Many sizes and power figures are still estimates, and the app marks them: check voltage, current and polarity with the maker before you buy or plug in. Suggestions are a starting point; your ears decide. Brand and product names belong to their owners; PedalSlate is independent and not affiliated with or endorsed by them."),
        pt=dict(kind="Planejador de pedalboard", tagline="Planeje seu pedalboard.",
                blurb="Escolha seus pedais e um estilo: receba uma sugestão de cadeia de sinal, tamanho do board e fonte. Para guitarra e baixo, em português e inglês.",
                hero="Planeje seu<br><em>pedalboard.</em>", eyebrow="Cadeia de sinal, tamanho e fonte",
                lead="Escolha os pedais que você tem ou quer comprar e um estilo de música. O PedalSlate sugere a ordem de ligação, o tamanho do board e o tipo de fonte. Para guitarra e baixo. Disponível em português e inglês. Em breve no Google Play.",
                feats=[("1 · Escolha", "Cerca de 500 pedais", "Busque por marca, modelo ou tipo, incluindo fabricantes brasileiros, ou adicione um pedal manualmente."),
                       ("2 · Ordene", "Uma cadeia para o seu estilo", "Nove estilos para guitarra e baixo, loop de efeitos do amp opcional e alternativas para testar, cada uma com uma explicação curta."),
                       ("3 · Monte", "Tamanho do board e fonte", "Um tamanho aproximado de board, as saídas e a corrente que sua fonte precisa e um plano que você pode compartilhar como texto.")],
                note="O PedalSlate não exige conta e funciona sem internet. Seus boards ficam no seu celular. Muitas medidas e valores de consumo ainda são estimativas, e o app os marca: confira tensão, corrente e polaridade com o fabricante antes de comprar ou ligar. As sugestões são um ponto de partida; quem decide é o seu ouvido. Marcas e nomes de produtos pertencem a seus donos; o PedalSlate é independente e não é afiliado nem endossado por eles."),
    ),
}
ORDER = ["gameslate", "bookslate", "stringslate", "jamslate", "songslate", "trackslate", "celestar", "pedalslate"]

# The home page groups the apps in categories (slug, English, Portuguese, apps in display order). Every app must be in exactly one.
CATEGORIES = [
    ("gaming", "Gaming", "Jogos", ["gameslate"]),
    ("music-books", "Music & Books", "Música e Livros", ["stringslate", "pedalslate", "jamslate", "songslate", "trackslate", "bookslate"]),
    ("others", "Others", "Outros", ["celestar"]),
]
assert sorted(a for c in CATEGORIES for a in c[3]) == sorted(ORDER)

# --- interface texts ----------------------------------------------------------------------
UI = {
    "en": dict(
        lang="en", home="Home", apps="Apps", about="About", contact="Contact", other="PT", other_label="Português",
        studio_eyebrow="Digital Slate Database", studio_h1="Small apps for<br><em>what's next.</em>",
        studio_lead="Independent Android apps for your next game, your next book, your next tune, your next jam, your next track, your next pedalboard and tonight's sky. No accounts, no clutter.",
        pick_eyebrow="Choose an app", pick_h2="Pick a slate.", details="See the app", privacy="Privacy", terms="Terms",
        shots_h="Screenshots", feats_eyebrow="What's inside", more_h="More from Digital Slate", more_eyebrow="Other apps",
        support="Support", legal_en="", policy="Privacy policy", termsfull="Terms of use", back="All apps",
        dev_eyebrow="About the developer", dev_h2="Made by one person.",
        dev_p="Digital Slate Database is an independent studio making small, useful Android apps.",
        dev_p2="Questions or privacy requests:", tagline="Small, useful apps for Android.", rights="© 2026 Digital Slate Database. All rights reserved.",
        site_desc="Digital Slate Database makes GameSlate, BookSlate, StringSlate, JamSlate, SongSlate, TrackSlate, CeleStar and PedalSlate: independent Android apps for games, books, guitars, pedalboards, jamming, songwriting, music practice and the night sky.",
        facts=["No accounts", "Free with ads", "Made in Brazil"],
    ),
    "pt": dict(
        lang="pt-BR", home="Início", apps="Apps", about="Sobre", contact="Contato", other="EN", other_label="English",
        studio_eyebrow="Digital Slate Database", studio_h1="Apps pequenos para<br><em>o que vem a seguir.</em>",
        studio_lead="Apps Android independentes para seu próximo jogo, seu próximo livro, sua próxima música, sua próxima jam, sua próxima faixa, seu próximo pedalboard e o céu desta noite. Sem contas, sem bagunça.",
        pick_eyebrow="Escolha um app", pick_h2="Escolha uma slate.", details="Ver o app", privacy="Privacidade", terms="Termos",
        shots_h="Capturas de tela", feats_eyebrow="O que tem dentro", more_h="Mais da Digital Slate", more_eyebrow="Outros apps",
        support="Suporte", legal_en="", policy="Política de privacidade", termsfull="Termos de uso", back="Todos os apps",
        dev_eyebrow="Sobre o desenvolvedor", dev_h2="Feito por uma pessoa.",
        dev_p="A Digital Slate Database é um estúdio independente que faz apps Android pequenos e úteis.",
        dev_p2="Dúvidas ou pedidos de privacidade:", tagline="Apps pequenos e úteis para Android.", rights="© 2026 Digital Slate Database. Todos os direitos reservados.",
        site_desc="A Digital Slate Database faz o GameSlate, o BookSlate, o StringSlate, o JamSlate, o SongSlate, o TrackSlate, o CeleStar e o PedalSlate: apps Android independentes para jogos, livros, guitarra, pedalboards, música, composição, prática musical e o céu noturno.",
        facts=["Sem contas", "Grátis com anúncios", "Feito no Brasil"],
    ),
}

FAVICON = ('<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 64 64%27%3E'
           '%3Crect width=%2764%27 height=%2764%27 rx=%2714%27 fill=%27%231b2838%27/%3E%3Cpath d=%27M14 40a18 18 0 0 1 36 0%27 fill=%27none%27 '
           'stroke=%27%2366c0f4%27 stroke-width=%278%27 stroke-linecap=%27round%27/%3E%3Cpath d=%27M32 40l8-18%27 stroke=%27%239bcb3b%27 '
           'stroke-width=%278%27 stroke-linecap=%27round%27/%3E%3C/svg%3E">')


def rel(frm: str, to: str) -> str:
    """Relative URL from page path `frm` ('' or 'gameslate/privacy/') to `to` (same style, from site root)."""
    f = [p for p in frm.split("/") if p]
    up = "../" * len(f)
    return (up + to) or "./"


def brand(app):
    a, b = APPS[app]["name"]
    return f'{a}<span>{b}</span>'


def page(path, lang, title, desc, body, accent=None, alt_path=None, extra_head=""):
    """path: page location from site root ('' for home, 'pt/bookslate/' ...)."""
    t = UI[lang]
    base_path = path[3:] if lang == "pt" else path          # path of the English twin
    en_path = base_path
    pt_path = "pt/" + base_path
    other_path = alt_path or (pt_path if lang == "en" else en_path)
    style = f' style="--accent:{accent}"' if accent else ""
    home = "pt/" if lang == "pt" else ""
    nav = (f'<a class="brand" href="{rel(path, home)}">Digital<span>Slate</span></a>'
           f'<nav aria-label="Main"><a href="{rel(path, home)}#apps">{t["apps"]}</a>'
           f'<a href="{rel(path, home)}#about">{t["about"]}</a><a href="{rel(path, home)}#contact">{t["contact"]}</a>'
           f'<a class="lang" href="{rel(path, other_path)}" hreflang="{"pt-BR" if lang=="en" else "en"}" lang="{"pt-BR" if lang=="en" else "en"}" title="{t["other_label"]}">{t["other"]}</a></nav>')
    footer_apps = " &nbsp;·&nbsp; ".join(f'<a href="{rel(path, home + a + "/")}">{"".join(APPS[a]["name"])}</a>' for a in ORDER)
    canon = f'{SITE}/{path}'
    return f'''<!doctype html>
<html lang="{t["lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0e131a">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="en" href="{SITE}/{en_path}">
<link rel="alternate" hreflang="pt-BR" href="{SITE}/{pt_path}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{canon}">
{FAVICON}
<link rel="stylesheet" href="{rel(path, "assets/style.css")}">
{extra_head}</head>
<body{style}>
<header><div class="wrap bar">{nav}</div></header>
<main>
{body}
</main>
<footer><div class="wrap foot">
<div><strong class="brand">Digital<span>Slate</span> Database</strong><br>{t["tagline"]}</div>
<div>{footer_apps}<br>{t["rights"]}</div>
</div></footer>
</body>
</html>
'''


def img(path_from, name, alt, w=450, h=800, lazy=True):
    lz = ' loading="lazy"' if lazy else ""
    return f'<img src="{rel(path_from, "assets/img/" + name + ".webp")}" alt="{alt}" width="{w}" height="{h}"{lz}>'


def app_card(path, lang, app):
    t, a = UI[lang], APPS[app]
    c = a[lang]
    home = "pt/" if lang == "pt" else ""
    shots = a["pt_shots"] if (lang == "pt" and "pt_shots" in a) else a["shots"]
    peeks = "".join(f'<span class="peek">{img(path, s, "")}</span>' for s in shots[:3])
    return f'''<article class="appcard" style="--accent:{a["accent"]}">
  <div class="top">{img(path, app + "-icon", "", 192, 192)}<div><div class="kind">{c["kind"]}</div><h3><a class="stretch" href="{rel(path, home + app + "/")}">{brand(app)}</a></h3></div></div>
  <p class="tg">{c["tagline"]}</p><p>{c["blurb"]}</p>
  <div class="peeks" aria-hidden="true">{peeks}</div>
  <div class="links"><span class="go">{t["details"]} →</span><span class="sub"><a href="{rel(path, home + app + "/privacy/")}">{t["privacy"]}</a> · <a href="{rel(path, home + app + "/terms/")}">{t["terms"]}</a></span></div>
</article>'''


def home_page(lang):
    t = UI[lang]
    path = "pt/" if lang == "pt" else ""
    chips = "".join(f'<a class="chip" href="#{slug}">{(en if lang == "en" else pt).replace("&", "&amp;")}</a>' for slug, en, pt, _ in CATEGORIES)
    groups = "".join(
        f'<div class="cat" id="{slug}"><h3 class="cathead">{(en if lang == "en" else pt).replace("&", "&amp;")}</h3><div class="apps">{"".join(app_card(path, lang, a) for a in apps)}</div></div>'
        for slug, en, pt, apps in CATEGORIES)
    facts = "".join(f"<li>{f}</li>" for f in t["facts"])
    body = f'''<div class="wrap hero">
  <div class="eyebrow">{t["studio_eyebrow"]}</div>
  <h1>{t["studio_h1"]}</h1>
  <p class="lead">{t["studio_lead"]}</p>
  <ul class="facts">{facts}</ul>
</div>
<section id="apps"><div class="wrap">
  <div class="eyebrow">{t["pick_eyebrow"]}</div><h2>{t["pick_h2"]}</h2>
  <nav class="chips" aria-label="{t["pick_eyebrow"]}">{chips}</nav>
  {groups}
</div></section>
<section id="about"><div class="wrap two">
  <div><div class="eyebrow">{t["dev_eyebrow"]}</div><h2>{t["dev_h2"]}</h2></div>
  <div><p>{t["dev_p"]}</p><p id="contact">{t["dev_p2"]} <a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
</div></section>'''
    legacy = ""
    if lang == "en":   # GameSlate's first website had its policy at /#privacy and /#terms; keep those links working
        legacy = ("<script>(function(){var m={'#privacy':'gameslate/privacy/','#terms':'gameslate/terms/'}[location.hash];"
                  "if(m)location.replace(m);})();</script>\n")
    return page(path, lang, "Digital Slate Database" + (" | Small apps for Android" if lang == "en" else " | Apps pequenos para Android"), t["site_desc"], body, extra_head=legacy)


def app_page(lang, app):
    t, a = UI[lang], APPS[app]
    c = a[lang]
    home = "pt/" if lang == "pt" else ""
    path = home + app + "/"
    shots = a["pt_shots"] if (lang == "pt" and "pt_shots" in a) else a["shots"]
    gallery = "".join(f'<figure class="shot">{img(path, s, c["tagline"])}</figure>' for s in shots)
    feats = "".join(f'<article class="card"><div class="tag">{x}</div><h3>{y}</h3><p>{z}</p></article>' for x, y, z in c["feats"])
    more = "".join(app_card(path, lang, o) for o in ORDER if o != app)
    body = f'''<div class="wrap hero app">
  <div class="herotext">
    <a class="crumb" href="{rel(path, home)}#apps">← {t["back"]}</a>
    <div class="eyebrow">{c["eyebrow"]}</div>
    <h1>{c["hero"]}</h1>
    <p class="lead">{c["lead"]}</p>
    <div class="actions">
      <!-- Add the Google Play button here once the listing is published. -->
      <a class="btn secondary" href="{rel(path, home + app + "/privacy/")}">{t["policy"]}</a>
      <a class="btn secondary" href="{rel(path, home + app + "/terms/")}">{t["termsfull"]}</a>
    </div>
  </div>
  <div class="heroshot"><div class="icon">{img(path, app + "-icon", "", 192, 192, lazy=False)}</div></div>
</div>
<section><div class="wrap">
  <div class="eyebrow">{t["shots_h"]}</div>
  <div class="gallery">{gallery}</div>
</div></section>
<section><div class="wrap">
  <div class="eyebrow">{t["feats_eyebrow"]}</div>
  <div class="grid">{feats}</div>
  <p class="note">{c["note"]}</p>
  <p class="note">{t["support"]}: <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div></section>
<section><div class="wrap">
  <div class="eyebrow">{t["more_eyebrow"]}</div><h2>{t["more_h"]}</h2>
  <div class="apps two">{more}</div>
</div></section>'''
    return page(path, lang, f'{"".join(a["name"])} | {c["tagline"]}', c["blurb"], body, accent=a["accent"])


def legal_page(lang, app, kind):
    a = APPS[app]
    home = "pt/" if lang == "pt" else ""
    path = f"{home}{app}/{kind}/"
    src = ROOT / "content" / "legal" / ("pt" if lang == "pt" else "") / f"{app}-{kind}.html"
    text = src.read_text()
    name = "".join(a["name"])
    if lang == "pt":
        what = "Política de privacidade" if kind == "privacy" else "Termos de uso"
        title, desc = f"{what} do {name}", f"{what} do app Android {name}."
    else:
        what = "Privacy policy" if kind == "privacy" else "Terms of use"
        title, desc = f'{name} {"Privacy Policy" if kind == "privacy" else "Terms of use"}', f"{what} for the {name} Android app."
    body = f'''<section class="legal"><div class="wrap policy">
<a class="crumb" href="{rel(path, home + app + "/")}">← {name}</a>
{text}
</div></section>'''
    other = f"{app}/{kind}/" if lang == "pt" else f"pt/{app}/{kind}/"
    return page(path, lang, title, desc, body, accent=a["accent"], alt_path=other)


def write(path, html):
    out = OUT / path / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)


def main():
    global OUT, PREFIX
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT))
    ap.add_argument("--root-site", action="store_true", help="building the domain-root site (no path prefix, writes sitemap.xml)")
    args = ap.parse_args()
    OUT = pathlib.Path(args.out).resolve()
    PREFIX = "" if args.root_site else "/digitalslate"
    if OUT != ROOT:
        shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    write("", home_page("en"))
    write("pt", home_page("pt"))
    for app in ORDER:
        write(app, app_page("en", app))
        write("pt/" + app, app_page("pt", app))
        for kind in ("privacy", "terms"):
            write(f"{app}/{kind}", legal_page("en", app, kind))
            write(f"pt/{app}/{kind}", legal_page("pt", app, kind))
    urls = [""] + [f"{a}/" for a in ORDER] + [f"{a}/{k}/" for a in ORDER for k in ("privacy", "terms")]
    urls += ["pt/"] + [f"pt/{a}/" for a in ORDER] + [f"pt/{a}/{k}/" for a in ORDER for k in ("privacy", "terms")]
    if args.root_site: (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "".join(f"<url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    # 404 page: project sites are served under /digitalslate/, so it needs absolute paths.
    (OUT / "404.html").write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Page not found | Digital Slate Database</title><meta name="robots" content="noindex">
<link rel="stylesheet" href="{PREFIX}/assets/style.css"></head>
<body><main><div class="wrap hero"><div class="eyebrow">404</div><h1>Page not found.</h1>
<p class="lead">That page does not exist. Pick an app instead.</p>
<div class="actions"><a class="btn primary" href="{PREFIX}/">Digital Slate Database</a><a class="btn secondary" href="{PREFIX}/pt/">Português</a></div></div></main></body></html>
''')
    print("built", len(urls), "pages into", OUT)


if __name__ == "__main__":
    main()

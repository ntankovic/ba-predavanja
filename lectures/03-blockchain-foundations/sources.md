# Izvori — Temelji blockchaina

Provjereno 2026-11-26 čitanjem teksta dokumenta (PDF izvučen s `pdftotext` ili službeni HTML). Za svaki izvor navedena je tvrdnja koju predavanje koristi i mjesto u dokumentu.

| Izvor | Mjesto | Tvrdnja u predavanju |
|---|---|---|
| NIST, *FIPS PUB 180-4: Secure Hash Standard (SHS)*, kolovoz 2015. <https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf> | objava standarda, t. 3 „Explanation”; §6.2 (SHA-256) | algoritmi su „sigurni” jer je računski neizvedivo pronaći poruku za zadani sažetak ili dvije različite poruke s istim sažetkom; svaka promjena poruke s vrlo velikom vjerojatnošću daje drukčiji sažetak; SHA-256 daje 256-bitni sažetak |
| Q. Dang, NIST *SP 800-107 Revision 1: Recommendation for Applications Using Approved Hash Algorithms*, kolovoz 2012. <https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-107r1.pdf> | §4.1 (Hash Function Properties); §4.2, Tablica 1 | definicije otpornosti na kolizije, praslike (jednosmjernost) i druge praslike (podmetanje); očekivana otpornost na kolizije L/2 bitova, na praslike L bitova; za SHA-256 kolizije 128 bitova, jednosmjernost 256 bitova |
| NIST, *FIPS 186-5: Digital Signature Standard (DSS)*, objavljeno 3. veljače 2023. <https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.186-5.pdf> | sažetak (Abstract); §3 (General Discussion); §6 (ECDSA); §7 (EdDSA) | potpis otkriva neovlaštenu izmjenu i potvrđuje identitet potpisnika; neporecivost: potpisnik ne može lako poreći potpis; privatni ključ mora ostati tajan; javni ključ ne mora biti tajan, ali mu se mora sačuvati cjelovitost; svatko može provjeriti potpis javnim ključem; ECDSA i EdDSA kao odobreni algoritmi |
| S. Josefsson, I. Liusvaara, *RFC 8032: Edwards-Curve Digital Signature Algorithm (EdDSA)*, IRTF, siječanj 2017. <https://www.rfc-editor.org/rfc/rfc8032> | §1, t. 4 | Ed25519: javni ključ 32 bajta, potpis 64 bajta |
| M. Stevens, E. Bursztein, P. Karpman, A. Albertini, Y. Markov, „The first collision for full SHA-1”, CRYPTO 2017. <https://shattered.io/static/shattered.pdf> | sažetak; slika 8 | dvije različite PDF datoteke s istim SHA-1 sažetkom |

Izračuni autora (ne iz izvora): SHA-256 sažeci nizova „tx1: 80 iz F na X” i „tx1: 90 iz F na X” i razlika od 120 bitova (Python `hashlib`); veličina dokaza pripadnosti ⌈log₂ n⌉ sažetaka.

## Nije provjereno u ovom krugu

- S. Haber, W. S. Stornetta, „How to Time-Stamp a Digital Document”, *Journal of Cryptology* 3(2), 1991, str. 99–111 (DOI 10.1007/BF00196791): spomenuto kao podrijetlo povezivanja zapisa sažecima. Springer traži prijavu, a prijašnja otvorena kopija vraća HTTP 404.
- R. C. Merkle, „A Digital Signature Based on a Conventional Encryption Function”, CRYPTO '87, LNCS 293 (DOI 10.1007/3-540-48184-2_32): spomenuto kao podrijetlo Merkleova stabla. Springer traži prijavu.
- W. Diffie, M. Hellman, „New Directions in Cryptography”, *IEEE Trans. Inf. Theory* 22(6), 1976: spomenuto kao podrijetlo javnog ključa, bez dohvata.
- A. Narayanan et al., *Bitcoin and Cryptocurrency Technologies*, Princeton University Press, 2016, <https://bitcoinbook.cs.princeton.edu/>: potvrđeni naslov i autori na stranici knjige; sadržaj i odjeljci poglavlja 1 nisu provjereni (PDF nacrta prevelik za dohvat).

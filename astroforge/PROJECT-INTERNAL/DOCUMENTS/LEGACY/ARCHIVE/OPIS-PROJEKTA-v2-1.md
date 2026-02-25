Ovaj dokument je sada sveobuhvatni "Blueprint" sustava. Integrira tvoju postojeću arhitekturu, nedavna "Headless UI" poboljšanja, te detaljan Roadmap za pretvaranje sustava u **AI-First Semantic Web Engine**.

***

# 📂 OPIS PROJEKTA: ASTROFORGE
**Verzija:** 2.1 (Cognitive Evolution & Semantic Integration)
**Status:** Active Development

## 1. SAŽETAK PROJEKTA
AstroForge je napredni **Python-to-Astro Static Site Generator (SSG)** dizajniran za industrijsku proizvodnju visokooptimiziranih, višejezičnih web stranica.

Niste izgradili samo "generator web stranica", već ste stvorili **most između strukturiranih podataka (YAML/Pydantic) i modernog frontend inženjeringa (Astro/Tailwind/React arhitektura)**. Ovo je arhitektura koja omogućuje odvajanje *sadržaja* od *koda*, što je san za SEO agencije i AI agente.

Cilj sustava je stvoriti **inteligentne digitalne entitete** (Knowledge Graph) koji su savršeno optimizirani za tražilice (SEO) i LLM agente, uz potpunu vizualnu fleksibilnost.

---

## 2. ARHITEKTURA SUSTAVA (Kognitivna Analiza)

Sustav se sastoji od tri ključna kognitivna sloja:

### A. Data Layer (Podatkovni Sloj) - *Istina*
*   **Tehnologija:** YAML datoteke validirane Python `pydantic` modelima.
*   **Funkcija:** Pydantic osigurava strogu validaciju ("fail-fast principle"). Ako podaci nisu ispravni, build se zaustavlja.
*   **Ključna inovacija:** **Universal Schema Identity**. Kroz `SchemaOrgIdentityModel` u `site.py`, sustav apstrahira bilo koji poslovni entitet (Restoran, Odvjetnik, Trener) u strukturirani format razumljiv strojevima.

### B. Logic Layer (Logički Sloj) - *Mozak*
*   **Tehnologija:** Python (Generator Engine).
*   **Funkcija:**
    *   Orkestrira **Multi-Tenancy** (više siteova iz jednog config foldera).
    *   `data_preparer.py` radi težak posao pretvaranja apstraktnih modela u konkretne props-e za Astro komponente.
    *   **SEO Automatizacija:** Logika za `hreflang`, `canonical`, Open Graph i Twitter cards je ugrađena duboko u sustav. Korisnik ne može "zaboraviti" SEO.

### C. Presentation Layer (Prezentacijski Sloj) - *Lice*
*   **Tehnologija:** Astro v5 + Tailwind CSS v4.
*   **Arhitektura:** **"Headless UI"**.
    *   Koristimo najmoderniji stack (`@tailwindcss/vite`).
    *   Stranice se grade kao statički HTML (`output_mode: static`), što jamči Core Web Vitals rezultate 100/100.
    *   Astro komponente su "ljušture" bez hardkodiranog stila; izgled se diktira isključivo kroz `master.css` i varijante (`data-variant`).

---

## 3. IDENTIFICIRANA USKA GRLA (Bottlenecks)

Iako je sustav robustan, identificirane su točke koje zahtijevaju evoluciju:

1.  **"Hardcoded" Component Mapping:** Trenutno je mapiranje tipova sekcija (`hero`, `faq`) na komponente ručno u kodu. To krši "Open/Closed Principle" ako želimo dodavati nove komponente bez diranja koda.
2.  **Asset Management (Slike):** Validacija postoji, ali ne i automatizacija. Korisnik (ili AI) mora ručno pripremiti i imenovati slike.
3.  **Rigidnost Dizajna (Riješeno u v2.0):** Prije su stilovi bili u HTML-u. Sada su prebačeni u `master.css`, ali sustav treba daljnju fleksibilnost kroz "Design System Config".

---

## 4. ROADMAP ZA EVOLUCIJU ("Cognitive Level 2.0")

Ovo je plan za podizanje sustava na razinu gdje može samostalno donositi odluke o dizajnu i strukturi podataka.

### A. Globalni "Knowledge Graph" & Structured Data (PRIORITET)
Cilj je pretvoriti web stranicu u povezanu bazu znanja, a ne skup nepovezanih informacija. Moramo ugraditi strukturirane podatke u **svaku sekciju na svakoj stranici**.

1.  **Single Source of Truth (SSOT):**
    *   Glavni entitet (Autor, Tvrtka) definira se JEDNOM u `site_config.yaml` s globalnim `@id` (npr. `https://domain.com/#identity`).
2.  **Duboko Povezivanje (Deep Linking):**
    *   Sve ostale sekcije moraju referencirati taj ID.
    *   *Primjer:* Na `/blog/post-1`, autor nije string, već referenca na glavni entitet (`author: { "@id": "..." }`).
3.  **Pokrivenost po Tipovima Stranica:**
    *   **Restoran:** Svaka stavka menija mora biti `MenuItem` unutar `Menu` sheme.
    *   **Usluge:** Cjenici i pricing tablice moraju biti `Offer` unutar `Service` ili `Product` sheme.
    *   **Scheduling:** Kalendar mora generirati `Schedule` ili `Event` podatke.
    *   **Blog:** Hijerarhija `Blog` -> `BlogPosting` -> `Author` -> `Person/Organization`.
4.  **Evaluacija:** Razviti automatiziranu provjeru (validator) koji osigurava da se generirani JSON-LD ne "krši" i da tvori valjan graf.

### B. Multijezični UI Elementi (Internationalization)
Trenutno su placeholderi hardkodirani (npr. `placeholder="Name"`). To nije prihvatljivo za višejezične sajtove.

*   **Rješenje:** U YAML konfiguraciju sekcija (npr. `contact_form`) uvesti rječnik prijevoda (`form_labels`).
*   **Primjer:** Umjesto stringa u kodu, Python prosljeđuje objekt: `{ "name_placeholder": "Vaše Ime", "submit_btn": "Pošalji" }`.

### C. AI-Native Image Pipeline
Iskoristiti Python okruženje za automatsku generaciju i obradu slika.

*   **Koncept:** U config dopustiti definiranje **prompta** za sliku umjesto putanje.
*   **Implementacija:** Skripta `scripts/generate_assets.py` koja koristi Flux/Midjourney API ili lokalni Stable Diffusion. Na temelju `seo.title` i `page_id` generira slike, konvertira ih u `.webp` i stavlja u `public/` folder prije builda.

### D. CMS Integracija: Ghost (Headless)
Za klijente koji trebaju dinamičko bloganje, sustav mora podržati vanjski izvor sadržaja.

*   **Plan:** Integracija sa **self-hosted Ghost CMS-om**.
*   AstroForge će se ponašati kao "Headless Frontend" za Ghost. Tijekom builda povlači članke putem API-ja i generira statičke HTML stranice koje prate našu strogu SEO i performance strukturu.

### E. Arhitektura "Atomic Design" i Dinamički Registar
Povećati fleksibilnost dizajna kroz konfiguraciju.

*   **Design System Config:** Uvesti polje `style_config: Dict[str, Any]` u Pydantic modele. To omogućuje AI-u da definira specifične varijable (npr. `accent_color`, `border_radius`) za pojedinu sekciju direktno iz YAML-a.
*   **Napredna "Slot" Arhitektura:** Omogućiti rekurzivnost u sekcijama (npr. `Grid` sekcija koja sadrži listu `Card` sekcija). To zahtijeva promjenu `SectionContentType` da podržava `children: List[SectionModel]`.

### F. Programmatic SEO Engine (PSEO)
Iskoristiti postojeći `generate_seo_library.py` koncept za masovnu produkciju.

*   Omogućiti `main.py` da čita **CSV/Excel/Database** izvor.
*   Dinamički "in-memory" kreirati tisuće `PageLangContentModel` objekata (npr. "Najbolji Yoga studio u [Grad]") bez potrebe za fizičkim kreiranjem tisuća YAML datoteka na disku.

### G. Developer Experience (DX): Hot-Reloading
Ubrzati rad AI Arhitekta.

*   Napraviti lagani Python "watcher" skriptu koja gleda promjene u `config/`.
*   Kada se YAML promijeni, skripta regenerira *samo* taj `.astro` file u `src/pages`.
*   Astro dev server (koji ima HMR) automatski osvježava preglednik.

### H. Semantičko Povezivanje (Smart Internal Linking)
Iskoristiti `tags` polje za automatsko generiranje sekcije "Povezani sadržaj".

*   **Implementacija:** U `data_preparer.py` dodati logiku koja pronalazi druge stranice s istim tagovima.
*   Ubaciti te podatke u kontekst rendera (`RELATED_PAGES`) kako bi Astro mogao generirati linkove na dnu stranice, pojačavajući SEO strukturu.

---

## 5. ZAKLJUČAK

AstroForge 2.0 evoluira iz generatora statičkih stranica u **inteligentni sustav za orkestraciju digitalnog prisustva**.

Fokusiranjem na **Knowledge Graph**, **potpunu modularnost dizajna** i **integraciju s AI alatima za generiranje sadržaja**, stvaramo infrastrukturu koja je otporna na budućnost i spremna za eru AI pretraživanja (Search Generative Experience).

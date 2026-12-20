# GeoZoo

An interactive 3D globe of the world's animals: spin it, tap a country and see which animals live there, with size, diet, habitat and facts for each one.

- Website: https://cola129.github.io/geozoo/
- All 177 countries on the map are filled in; the database has 176 animals (mammals, birds, reptiles, amphibians, fish, insects).
- Spin the globe by dragging, zoom with the mouse wheel, a pinch or the +/− buttons. Tapping a country turns the globe to it.
- Search works for both animals and countries. Picking an animal highlights every country where it lives.
- Filters by class and search inside a country; «Random animal» and «Random country» buttons.
- Direct links: `#422` opens a country by its ISO number (Lebanon), `#a-panda` opens an animal.
- Each country shows the best-known animals of its region plus local species — not its complete fauna.
- Every animal has a photo from Wikimedia Commons (free licenses only, with author and license under each photo). They are picked automatically by `tools/photos.py` (Actions → «Фото животных»).
- The site is a plain static page in the `docs/` folder and is served via GitHub Pages. No build step.
- Animals: `docs/animals.js`. Countries and their animals: `docs/countries.js`. Map: `docs/countries-110m.json` (Natural Earth via world-atlas). Libraries in `docs/lib/` (d3-geo, d3-array, topojson-client).

# GeoZoo

Интерактивный 3D-глобус животных мира: крути его, нажимай на страну и смотри, какие звери там водятся, — с размером, питанием, местом обитания и фактами о каждом.

- Сайт: https://cola129.github.io/geozoo/
- Заполнены все 177 стран на карте, в базе 176 животных (млекопитающие, птицы, рептилии, амфибии, рыбы, насекомые).
- Глобус крутится перетаскиванием, приближается колесом мыши, щипком или кнопками +/−. При клике на страну глобус поворачивается к ней.
- Поиск работает и по зверям, и по странам. Если выбрать зверя, подсвечиваются все страны, где он живёт.
- Фильтры по классам и поиск внутри страны; кнопки «Случайный зверь» и «Случайная страна».
- Прямые ссылки: `#422` открывает страну по ISO-номеру (Ливан), `#a-panda` — животное.
- По каждой стране показаны самые известные звери её региона и местные виды — это не полный перечень фауны.
- У каждого зверя фото с Викисклада (только свободные лицензии, автор и лицензия подписаны под фото). Подбираются сами скриптом `tools/photos.py` (Actions → «Фото животных»).
- Сайт — обычная статичная страница, лежит в папке `docs/` и раздаётся через GitHub Pages. Сборка не нужна.
- Животные: `docs/animals.js`. Страны и их звери: `docs/countries.js`. Карта: `docs/countries-110m.json` (Natural Earth через world-atlas). Библиотеки в `docs/lib/` (d3-geo, d3-array, topojson-client).

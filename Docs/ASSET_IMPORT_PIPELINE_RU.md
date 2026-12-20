# Импорт ассетов SIBERIAN FISHING

## Обязательные условия
1. Ассет должен быть бесплатным, без пробного периода и платной подписки.
2. Лицензия должна прямо разрешать коммерческое использование.
3. Источник — страница автора или официальный каталог, не пиратская копия.
4. До добавления в игру проверить геометрию, UV, материалы, масштаб, нормали и LOD.
5. Сохранить ссылку, автора, лицензию и дату проверки в каталоге проекта.
6. Скачивание не означает импорт; импорт не означает, что ассет уже проверен в игровом билде.

## Папки UE
- Content/SF/Environment/Landscape
- Content/SF/Environment/Ice
- Content/SF/Environment/Snow
- Content/SF/Environment/Vegetation
- Content/SF/Environment/Props
- Content/SF/Characters/FirstPerson
- Content/SF/Fish/Species
- Content/SF/Fish/Animations
- Content/SF/Fishing/Rods
- Content/SF/Fishing/Lures
- Content/SF/Fishing/Baits
- Content/SF/UI
- Content/SF/Audio
- Content/SF/VFX
- Content/SF/Maps

## Импорт модели
- Предпочитать FBX для Unreal; GLB при необходимости предварительно конвертировать в совместимый формат.
- Проверить реальный масштаб в сантиметрах.
- Проверить ориентацию осей, pivot, smoothing groups, tangent space и нормали.
- Проверить количество материалов и текстурных наборов.
- Создать LOD либо использовать готовые уровни детализации.
- Для растительности настроить culling distance и инстансинг.
- Для рыб отдельно проверить, есть ли настоящий скелет и анимации: наличие нескольких меш-частей не равно полноценному skeletal rig.

## Импорт PBR
- Base Color — sRGB.
- Normal — не sRGB, Compression Settings = Normalmap.
- Roughness/Metallic/AO — упакованные каналы ORM при необходимости.
- Проверить DirectX/OpenGL normal orientation.
- Не ставить 8K/16K карты на весь уровень.
- Сделать Material Instance с параметрами масштаба, roughness, normal intensity и tint.

## Контроль перед публикацией
- Скриншот модели в UE на нейтральном фоне.
- Скриншот модели в реальном освещении карты.
- Проверка коллизии и масштаба рядом с персонажем.
- Проверка LOD на расстоянии.
- Проверка бюджета памяти и FPS.
- Для собственных моделей обязательно показать пользователю превью до публикации.
# Переход SIBERIAN FISHING на Blueprint (RU)

## Что изменено
Файл `SIBERIAN-FISHING.uproject` больше не объявляет модуль `SiberianFishing`. Поэтому Unreal Engine не должен пытаться компилировать этот C++-модуль при открытии проекта. В `DefaultEngine.ini` убрана ссылка на нативный класс GameMode, которого редактор не может загрузить без сборки; временно используется стандартный `GameModeBase`.

Существующие файлы в `Source/` намеренно сохранены как исходный материал. Они не являются Blueprint-ассетами и сами по себе не исполняются в Blueprint-only режиме.

## Следующий шаг в редакторе
1. Открыть `SIBERIAN-FISHING.uproject` в Unreal Engine 5.9.
2. Если редактор открылся без окна компиляции C++, это подтверждает только загрузку пустого Blueprint-capable проекта, а не готовность игры.
3. Создать Blueprint Class на основе Character: `BP_SFisherCharacter`.
4. Добавить Camera Component, установить FOV 90, расположение камеры примерно Z=64.
5. Создать Blueprint GameMode: `BP_SFisherGameMode`, назначить Default Pawn Class = `BP_SFisherCharacter`, затем назначить GameMode в Project Settings → Maps & Modes.
6. Создать Input Actions/Mapping Context (Enhanced Input) либо временно использовать Project Settings → Input для WASD, мыши и E.
7. Только после появления и проверки этих ассетов начинать перенос рыбалки и сохранений.

## Что нельзя считать готовым
- Перенос C++ в Blueprint автоматически не выполнен.
- Нет готовой карты, персонажа, удочки, лунки, рыбы, UI или сетевого backend.
- Никакой EXE ещё не собран и не проверен.

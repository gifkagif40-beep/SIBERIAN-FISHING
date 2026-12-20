#include "SFSaveGameSubsystem.h"

#include "Kismet/GameplayStatics.h"
#include "SFFishingSaveGame.h"

void USFSaveGameSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    if (!LoadProgress())
    {
        CreateFreshSave();
        SaveProgress();
    }
}

void USFSaveGameSubsystem::Deinitialize()
{
    SaveProgress();
    Super::Deinitialize();
}

bool USFSaveGameSubsystem::SaveProgress()
{
    if (!IsValid(SaveData))
    {
        return false;
    }

    SaveData->LastSavedAtUtc = FDateTime::UtcNow();
    return UGameplayStatics::SaveGameToSlot(SaveData, SaveSlotName, UserIndex);
}

bool USFSaveGameSubsystem::LoadProgress()
{
    if (!UGameplayStatics::DoesSaveGameExist(SaveSlotName, UserIndex))
    {
        return false;
    }

    USaveGame* LoadedObject = UGameplayStatics::LoadGameFromSlot(SaveSlotName, UserIndex);
    USFFishingSaveGame* LoadedSave = Cast<USFFishingSaveGame>(LoadedObject);
    if (!IsValid(LoadedSave))
    {
        return false;
    }

    if (LoadedSave->SaveVersion != 1)
    {
        return false;
    }

    SaveData = LoadedSave;
    return true;
}

USFFishingSaveGame* USFSaveGameSubsystem::GetSaveData() const
{
    return SaveData;
}

void USFSaveGameSubsystem::CreateFreshSave()
{
    SaveData = Cast<USFFishingSaveGame>(
        UGameplayStatics::CreateSaveGameObject(USFFishingSaveGame::StaticClass()));
}
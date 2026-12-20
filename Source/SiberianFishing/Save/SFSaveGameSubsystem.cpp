#include "SFSaveGameSubsystem.h"

#include "Kismet/GameplayStatics.h"
#include "SFFishingSaveGame.h"
#include "../Fish/SFFishSpeciesData.h"

void USFSaveGameSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    if (UGameplayStatics::DoesSaveGameExist(SaveSlotName, UserIndex))
    {
        if (!LoadProgress())
        {
            UE_LOG(LogTemp, Error, TEXT("SIBERIAN FISHING: existing save could not be loaded. It was left untouched."));
        }
        return;
    }

    CreateFreshSave();
    SaveProgress();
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

bool USFSaveGameSubsystem::RecordCatch(USFFishSpeciesData* Species, float LengthCm, float WeightKg, FName WaterbodyId)
{
    if (!IsValid(SaveData) || !IsValid(Species) || Species->bProtectedSpecies || Species->Rarity == ESFFishRarity::Protected || LengthCm <= 0.0f || WeightKg <= 0.0f)
    {
        return false;
    }

    FSFCatchRecord Record;
    Record.Species = Species;
    Record.LengthCm = LengthCm;
    Record.WeightKg = WeightKg;
    Record.WaterbodyId = WaterbodyId;
    Record.CaughtAtUtc = FDateTime::UtcNow();
    SaveData->CatchJournal.Add(Record);
    return SaveProgress();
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
#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "SFInteractable.generated.h"

UINTERFACE(BlueprintType)
class USFInteractable : public UInterface
{
    GENERATED_BODY()
};

class SIBERIANFISHING_API ISFInteractable
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="Interaction")
    void Interact(AActor* InteractingActor);

    UFUNCTION(BlueprintNativeEvent, BlueprintCallable, Category="Interaction")
    FText GetInteractionPrompt() const;
};
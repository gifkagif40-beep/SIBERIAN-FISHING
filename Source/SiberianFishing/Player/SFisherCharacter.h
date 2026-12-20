#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "SFisherCharacter.generated.h"

class UCameraComponent;

UCLASS()
class SIBERIANFISHING_API ASFisherCharacter : public ACharacter
{
    GENERATED_BODY()

public:
    ASFisherCharacter();

protected:
    virtual void BeginPlay() override;
    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;

private:
    UPROPERTY(VisibleAnywhere, Category="Camera")
    TObjectPtr<UCameraComponent> FirstPersonCamera;

    void MoveForward(float Value);
    void MoveRight(float Value);
    void Turn(float Value);
    void LookUp(float Value);
    void Interact();
};
#include "SFisherCharacter.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "Engine/World.h"
#include "../Interaction/SFInteractable.h"

ASFisherCharacter::ASFisherCharacter()
{
    PrimaryActorTick.bCanEverTick = false;

    GetCapsuleComponent()->InitCapsuleSize(42.0f, 96.0f);

    FirstPersonCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FirstPersonCamera"));
    FirstPersonCamera->SetupAttachment(GetCapsuleComponent());
    FirstPersonCamera->SetRelativeLocation(FVector(0.0f, 0.0f, 64.0f));
    FirstPersonCamera->bUsePawnControlRotation = true;
    FirstPersonCamera->SetFieldOfView(90.0f);

    bUseControllerRotationYaw = true;
    bUseControllerRotationPitch = false;
    bUseControllerRotationRoll = false;

    GetCharacterMovement()->bOrientRotationToMovement = false;
    GetCharacterMovement()->MaxWalkSpeed = 300.0f;
    GetCharacterMovement()->MaxWalkSpeedCrouched = 120.0f;
    GetCharacterMovement()->BrakingDecelerationWalking = 1200.0f;
    GetCharacterMovement()->AirControl = 0.15f;
}

void ASFisherCharacter::BeginPlay()
{
    Super::BeginPlay();
}

void ASFisherCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);

    PlayerInputComponent->BindAxis("MoveForward", this, &ASFisherCharacter::MoveForward);
    PlayerInputComponent->BindAxis("MoveRight", this, &ASFisherCharacter::MoveRight);
    PlayerInputComponent->BindAxis("Turn", this, &ASFisherCharacter::Turn);
    PlayerInputComponent->BindAxis("LookUp", this, &ASFisherCharacter::LookUp);
    PlayerInputComponent->BindAction("Interact", IE_Pressed, this, &ASFisherCharacter::Interact);
}

void ASFisherCharacter::MoveForward(float Value)
{
    if (Controller && FMath::Abs(Value) > KINDA_SMALL_NUMBER)
    {
        AddMovementInput(FRotationMatrix(Controller->GetControlRotation()).GetUnitAxis(EAxis::X), Value);
    }
}

void ASFisherCharacter::MoveRight(float Value)
{
    if (Controller && FMath::Abs(Value) > KINDA_SMALL_NUMBER)
    {
        AddMovementInput(FRotationMatrix(Controller->GetControlRotation()).GetUnitAxis(EAxis::Y), Value);
    }
}

void ASFisherCharacter::Turn(float Value)
{
    AddControllerYawInput(Value);
}

void ASFisherCharacter::LookUp(float Value)
{
    AddControllerPitchInput(Value);
}

void ASFisherCharacter::Interact()
{
    if (!FirstPersonCamera)
    {
        return;
    }

    const FVector Start = FirstPersonCamera->GetComponentLocation();
    const FVector End = Start + FirstPersonCamera->GetForwardVector() * 250.0f;

    FHitResult Hit;
    FCollisionQueryParams QueryParams(SCENE_QUERY_STAT(SFisherInteraction), false, this);

    if (GetWorld()->LineTraceSingleByChannel(Hit, Start, End, ECC_Visibility, QueryParams))
    {
        AActor* TargetActor = Hit.GetActor();
        if (IsValid(TargetActor) && TargetActor->GetClass()->ImplementsInterface(USFInteractable::StaticClass()))
        {
            ISFInteractable::Execute_Interact(TargetActor, this);
        }
    }
}
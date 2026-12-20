#include "SFisherGameMode.h"
#include "../Player/SFisherCharacter.h"

ASFisherGameMode::ASFisherGameMode()
{
    DefaultPawnClass = ASFisherCharacter::StaticClass();
}
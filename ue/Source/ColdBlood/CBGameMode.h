#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "PostState.h"
#include "CBGameMode.generated.h"

UCLASS()
class ACBWalker : public ACharacter
{
    GENERATED_BODY()
public:
    ACBWalker();
    virtual void Tick(float DeltaSeconds) override;
private:
    bool bCaptured = false;
    bool bLookPassed = false;
    int32 LookStep = 0;
    int32 InspectionStep = 0;
    UPROPERTY()
    TObjectPtr<class ACameraActor> InspectionCamera;
};

UCLASS()
class ACBPostHUD : public AHUD
{
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};

UCLASS()
class ACBGameMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    ACBGameMode();
    virtual void RestartPlayer(AController* NewPlayer) override;
    virtual void StartPlay() override;
    ColdBlood::FPostState Post;
    void OpenGate();

private:
    UPROPERTY()
    TObjectPtr<UStaticMesh> Cube;
    UPROPERTY()
    TObjectPtr<AActor> Gate;

    AActor* Block(FVector Position, FVector Dimensions);
};

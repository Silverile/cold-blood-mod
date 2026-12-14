#include "CBGameMode.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/Controller.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"
#include "UObject/ConstructorHelpers.h"

using ColdBlood::EPostStage;
using ColdBlood::FPostState;

static bool IsVillage(const UWorld* World)
{
    return World->GetMapName() == World->StreamingLevelsPrefix + TEXT("Village");
}

ACBWalker::ACBWalker()
{
    PrimaryActorTick.bCanEverTick = true;
    bUseControllerRotationYaw = true;
    auto* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Eyes"));
    Camera->SetupAttachment(GetRootComponent());
    Camera->SetRelativeLocation(FVector(0, 0, 65));
    Camera->bUsePawnControlRotation = true;
}

void ACBWalker::Tick(float DeltaSeconds)
{
    Super::Tick(DeltaSeconds);
    auto* PC = Cast<APlayerController>(GetController());
    auto* Mode = GetWorld()->GetAuthGameMode<ACBGameMode>();
    if (!PC || !PC->IsLocalController() || !Mode) return;

    float DX = 0, DY = 0;
    PC->GetInputMouseDelta(DX, DY);
    AddControllerYawInput(DX * 0.3f);
    AddControllerPitchInput(DY * 0.3f);
    AddMovementInput(GetActorForwardVector(), PC->IsInputKeyDown(EKeys::W) - PC->IsInputKeyDown(EKeys::S));
    AddMovementInput(GetActorRightVector(), PC->IsInputKeyDown(EKeys::D) - PC->IsInputKeyDown(EKeys::A));

    if (IsVillage(GetWorld()))
    {
#if !UE_BUILD_SHIPPING
        static const bool Smoke = FParse::Param(FCommandLine::Get(), TEXT("CBVillageSmoke"));
        if (Smoke)
        {
            const float Time = GetWorld()->GetTimeSeconds();
            if (Time >= 1 && Time < 2) AddMovementInput(GetActorForwardVector());
            if (Time >= 5 && !bCaptured)
            {
                bCaptured = true;
                const FVector Location = GetActorLocation();
                const bool Grounded = GetCharacterMovement()->IsMovingOnGround();
                const bool Passed = Grounded && Location.Y > 400 && FMath::Abs(Location.Z) < 250;
                UE_LOG(LogTemp, Display, TEXT("CB_WALK %s location=%s grounded=%d"),
                    Passed ? TEXT("PASS") : TEXT("FAIL"), *Location.ToString(), Grounded);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                    FPaths::ProjectSavedDir() / TEXT("VillageSmoke.png")), false, false);
            }
            if (Time > 8 && !FScreenshotRequest::IsScreenshotRequested()) FPlatformMisc::RequestExit(false);
        }
#endif
        return;
    }
    const FVector P = GetActorLocation();
    auto& Post = Mode->Post;
    Post.Update(P.X, P.Y);
    if (PC->WasInputKeyJustPressed(EKeys::F)) Post.Use(P.X, P.Y);
    if (Post.Stage == EPostStage::Question)
    {
        if (PC->WasInputKeyJustPressed(EKeys::One)) Post.Answer(false);
        else if (PC->WasInputKeyJustPressed(EKeys::Two))
        {
            Post.Answer(true);
            Mode->OpenGate();
        }
    }
}

ACBGameMode::ACBGameMode()
{
    DefaultPawnClass = ACBWalker::StaticClass();
    HUDClass = ACBPostHUD::StaticClass();
    static ConstructorHelpers::FObjectFinder<UStaticMesh> Box(TEXT("/Engine/BasicShapes/Cube.Cube"));
    Cube = Box.Object;
}

void ACBGameMode::RestartPlayer(AController* NewPlayer)
{
    // Уровень Entry не обязан содержать PlayerStart.
    const bool Village = IsVillage(GetWorld());
    RestartPlayerAtTransform(NewPlayer, FTransform(
        FRotator(0, Village ? 90 : 0, 0), FVector(0, 0, Village ? 120 : 10)));
}

AActor* ACBGameMode::Block(FVector Position, FVector Dimensions)
{
    auto* Part = GetWorld()->SpawnActor<AStaticMeshActor>(Position, FRotator::ZeroRotator);
    if (!Part) return nullptr;
    auto* Mesh = Part->GetStaticMeshComponent();
    Mesh->SetMobility(EComponentMobility::Movable);
    Mesh->SetStaticMesh(Cube);
    Mesh->SetCollisionProfileName(TEXT("BlockAll"));
    Part->SetActorScale3D(Dimensions / 100.0);
    return Part;
}

void ACBGameMode::StartPlay()
{
    if (IsVillage(GetWorld()))
    {
        Super::StartPlay();
        return;
    }
    // Координаты в сантиметрах. Пол ниже точки появления на пустой карте Entry.
    constexpr int X = FPostState::GateX;
    Block({900, 0, -120}, {3200, 1400, 40});
    for (int Side : {-1, 1})
    {
        Block({900, Side * 680.0, 50}, {3200, 40, 300});
        Block({X, Side * 425.0, 80}, {80, 490, 360});
        Block({X - 60, Side * 175.0, 60}, {50, 30, 320});
    }
    Block({-680, 0, 50}, {40, 1400, 300});
    Block({2480, 0, 50}, {40, 1400, 300});
    Block({X, 0, 245}, {240, 1100, 40});
    Block({X - 60, FPostState::TerminalY, 35}, {45, 70, 65});
    Gate = Block({X, 0, 50}, {35, 360, 300});
    GetWorld()->SpawnActor<ADirectionalLight>(FVector(0, 0, 600), FRotator(-45, 25, 0));
    Super::StartPlay();
}

void ACBGameMode::OpenGate()
{
    if (Gate)
    {
        Gate->Destroy();
        Gate = nullptr;
    }
}

void ACBPostHUD::DrawHUD()
{
    Super::DrawHUD();
    const auto* Mode = GetWorld()->GetAuthGameMode<ACBGameMode>();
    const APawn* Pawn = PlayerOwner ? PlayerOwner->GetPawn() : nullptr;
    if (!Canvas || !Mode || !Pawn || IsVillage(GetWorld())) return;
    const FVector P = Pawn->GetActorLocation();
    FString Hint;
    switch (Mode->Post.Stage)
    {
        case EPostStage::Approach:
            Hint = FPostState::AtTerminal(P.X, P.Y)
                ? TEXT("F   Вызвать дежурного")
                : TEXT("Подойдите к переговорному устройству справа от ворот.");
            break;
        case EPostStage::Question:
            Hint = TEXT("Дежурный: Когда пойдёт почта?\n1   На закате.      2   С первым туманом.");
            break;
        case EPostStage::Refused: Hint = TEXT("Отказано.   F   Повторить вызов"); break;
        case EPostStage::Cleared: Hint = TEXT("Проход открыт. Пройдите за ворота."); break;
        case EPostStage::Finished: Hint = TEXT("Пост пройден."); break;
    }
    DrawRect(FLinearColor(0.01f, 0.02f, 0.025f, 0.82f), 18, 18, Canvas->SizeX - 36, 102);
    DrawText(TEXT("КОНТРОЛЬНЫЙ ПОСТ     /     WASD + мышь"), FLinearColor(0.8f, 0.68f, 0.35f), 34, 30);
    DrawText(Hint, FLinearColor::White, 34, 55, nullptr, 1.25f);
}

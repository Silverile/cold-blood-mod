#include "CBGameMode.h"
#include "Camera/CameraComponent.h"
#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Canvas.h"
#include "Engine/DirectionalLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/RectLight.h"
#include "Components/RectLightComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Controller.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UnrealClient.h"
#include "UObject/ConstructorHelpers.h"

using ColdBlood::EPostStage;
using ColdBlood::FPostState;

static bool IsCampMap(const UWorld* World)
{
    const FString Name = World->GetMapName();
    return Name == World->StreamingLevelsPrefix + TEXT("AshCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("BaseCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("CupCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("LivedCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("HearthCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("KitCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("HouseCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("YardCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("WindCordon");
}

static bool IsOutdoorMap(const UWorld* World)
{
    const FString Name = World->GetMapName();
    return Name == World->StreamingLevelsPrefix + TEXT("Village")
        || Name == World->StreamingLevelsPrefix + TEXT("ArtCordon")
        || Name == World->StreamingLevelsPrefix + TEXT("DetailCordon")
        || IsCampMap(World)
        || Name == World->StreamingLevelsPrefix + TEXT("Cordon");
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
#if !UE_BUILD_SHIPPING
    static const bool Smoke = FParse::Param(FCommandLine::Get(), TEXT("CBVillageSmoke"));
    static const bool Tour = FParse::Param(FCommandLine::Get(), TEXT("CBRookieTour"));
    const bool Hearth = Tour && GetWorld()->GetMapName().EndsWith(TEXT("HearthCordon"));
    const bool Kit = Tour && GetWorld()->GetMapName().EndsWith(TEXT("KitCordon"));
    const bool House = Tour && GetWorld()->GetMapName().EndsWith(TEXT("HouseCordon"));
    const bool Yard = Tour && GetWorld()->GetMapName().EndsWith(TEXT("YardCordon"));
    const bool Wind = GetWorld()->GetMapName().EndsWith(TEXT("WindCordon"));
    static const bool Clip = FParse::Param(FCommandLine::Get(), TEXT("CBWindClip"));
    if (Wind && Clip)
    {
        constexpr int32 Cameras[] = {14, 13, 17};
        if (FScreenshotRequest::IsScreenshotRequested()) return;
        const int32 Shot = InspectionStep / 144;
        const int32 Frame = InspectionStep % 144;
        if (Shot == UE_ARRAY_COUNT(Cameras))
        {
            UE_LOG(LogTemp, Display, TEXT("CB_WIND frames=288 dt=%f"), DeltaSeconds);
            FPlatformMisc::RequestExit(false);
            return;
        }
        if (Frame == 0)
        {
            const FName Tag(*FString::Printf(TEXT("Rookie%02d"), Cameras[Shot]));
            InspectionCamera = nullptr;
            for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It)
                if (It->ActorHasTag(Tag)) { InspectionCamera = *It; break; }
            if (!InspectionCamera) { FPlatformMisc::RequestExit(false); return; }
            PC->SetViewTarget(InspectionCamera);
        }
        if (Frame >= 48)
        {
            const FString File = FString::Printf(TEXT("WindClip/%04d.png"), Shot*96 + Frame-48);
            FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                FPaths::ProjectSavedDir() / File), false, false);
        }
        ++InspectionStep;
        return;
    }
    if (Tour && (Wind || Yard || House || Kit || Hearth || GetWorld()->GetMapName().EndsWith(TEXT("LivedCordon"))))
    {
        const float Time = GetWorld()->GetTimeSeconds();
        if (Time < 2.f + 1.15f * InspectionStep || FScreenshotRequest::IsScreenshotRequested()) return;
        if (InspectionStep % 2 == 0)
        {
            const FName Tag(*FString::Printf(TEXT("Rookie%02d"), InspectionStep / 2));
            InspectionCamera = nullptr;
            for (TActorIterator<ACameraActor> It(GetWorld()); It; ++It)
            {
                if (!It->ActorHasTag(Tag)) continue;
                InspectionCamera = *It;
                break;
            }
            if (!InspectionCamera)
            {
                UE_LOG(LogTemp, Display, TEXT("CB_TOUR frames=%d"), InspectionStep / 2);
                FPlatformMisc::RequestExit(false);
                return;
            }
            PC->SetViewTarget(InspectionCamera);
        }
        else
        {
            const FString File = FString::Printf(TEXT("%s%02d.png"), Wind ? TEXT("Wind") : Yard ? TEXT("Yard") : House ? TEXT("House") : Kit ? TEXT("Kit") : Hearth ? TEXT("Hearth") : TEXT("Rookie"), InspectionStep / 2);
            FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                FPaths::ProjectSavedDir() / File), false, false);
        }
        ++InspectionStep;
        return;
    }
    static const bool Review = FParse::Param(FCommandLine::Get(), TEXT("CBCupReview"));
    if (Review && IsCampMap(GetWorld()))
    {
        const float Time = GetWorld()->GetTimeSeconds();
        const FVector Center(484,48,44.5);
        if (!InspectionCamera)
        {
            InspectionCamera = GetWorld()->SpawnActor<ACameraActor>();
            if (!InspectionCamera) return;
            PC->SetViewTarget(InspectionCamera);
            auto* Camera = InspectionCamera->GetCameraComponent();
            Camera->bConstrainAspectRatio = false;
            auto& PP = Camera->PostProcessSettings;
            PP.bOverride_DepthOfFieldFstop = true;
            PP.DepthOfFieldFstop = 12;
            PP.bOverride_AutoExposureBias = true;
            PP.AutoExposureBias = 1.f;
            PP.bOverride_DepthOfFieldFocalDistance = true;
            PP.bOverride_MotionBlurAmount = true;
            PP.MotionBlurAmount = 0;
        }
        if (InspectionStep < 6 && Time > 1.f + InspectionStep * 1.65f)
        {
            const int32 Index = InspectionStep / 2;
            if (InspectionStep % 2 == 0)
            {
                const FVector Offsets[] = {{57,-58,17}, {44,-9,13}, {-41,7,23}};
                const float Fov[] = {43, 46, 46};
                const FVector D = Offsets[Index];
                InspectionCamera->SetActorLocationAndRotation(Center+D, (-D).Rotation());
                auto* Camera = InspectionCamera->GetCameraComponent();
                Camera->SetFieldOfView(Fov[Index]);
                Camera->PostProcessSettings.DepthOfFieldFocalDistance = D.Size()-4;
                if (Index > 0)
                {
                    // Два макрокадра с дополнительным рассеянным светом.
                    const FVector L(Index == 1 ? 28 : -28, 38, 22);
                    if (auto* Light = GetWorld()->SpawnActor<ARectLight>(Center+L, (-L).Rotation()))
                    {
                        auto* Rect = Light->FindComponentByClass<URectLightComponent>();
                        if (!Rect) return;
                        Rect->SetMobility(EComponentMobility::Movable);
                        Rect->SetSourceWidth(24);
                        Rect->SetSourceHeight(46);
                        Rect->SetAttenuationRadius(120);
                        Rect->SetIntensity(20.f);
                    }
                }
            }
            else
            {
                const FString Filename = FString::Printf(TEXT("%s_Cup%d.png"), *GetWorld()->GetMapName(), Index);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                    FPaths::ProjectSavedDir() / Filename), false, false);
            }
            ++InspectionStep;
        }
        if (InspectionStep == 6 && !FScreenshotRequest::IsScreenshotRequested())
            FPlatformMisc::RequestExit(false);
        return;
    }
    if (Smoke && GetWorld()->GetTimeSeconds() >= 2.5f && LookStep < 4)
    {
        const float Pitch = FRotator::NormalizeAxis(PC->GetControlRotation().Pitch);
        if (LookStep == 0) DY = 10;
        if (LookStep == 1) { bLookPassed = Pitch > 0; DY = -20; }
        if (LookStep == 2) { bLookPassed &= Pitch < 0; DY = 10; }
        if (LookStep == 3)
        {
            bLookPassed &= FMath::Abs(Pitch) < 0.1f;
            UE_LOG(LogTemp, Display, TEXT("CB_LOOK %s"), bLookPassed ? TEXT("PASS") : TEXT("FAIL"));
        }
        ++LookStep;
    }
#endif
    AddControllerYawInput(DX * 0.3f);
    // MouseY положителен при движении вверх, стандартный InputPitchScale UE отрицателен.
    AddControllerPitchInput(-DY * 0.3f);
    AddMovementInput(GetActorForwardVector(), PC->IsInputKeyDown(EKeys::W) - PC->IsInputKeyDown(EKeys::S));
    AddMovementInput(GetActorRightVector(), PC->IsInputKeyDown(EKeys::D) - PC->IsInputKeyDown(EKeys::A));

    if (IsOutdoorMap(GetWorld()))
    {
#if !UE_BUILD_SHIPPING
        if (Smoke)
        {
            const float Time = GetWorld()->GetTimeSeconds();
            const bool Ash = IsCampMap(GetWorld());
            if (Time >= 1 && Time < (Ash ? 1.32f : 2.f)) AddMovementInput(GetActorForwardVector());
            if (Time >= 5 && !bCaptured)
            {
                bCaptured = true;
                const FVector Location = GetActorLocation();
                const bool Grounded = GetCharacterMovement()->IsMovingOnGround();
                const bool Cordon = GetWorld()->GetMapName().EndsWith(TEXT("Cordon"));
                int32 Mismatches = 0;
                if (Cordon)
                {
                    // Сверка вертикальных лучей с исходным CFORM, шаг 200 м.
                    for (int32 X = -2; X <= 2; ++X)
                    {
                        for (int32 Y = -2; Y <= 2; ++Y)
                        {
                            const FVector Top(X * 20000, Y * 20000, 20000);
                            const bool Hit = GetWorld()->LineTraceTestByChannel(Top, Top - FVector(0, 0, 30000), ECC_Visibility);
                            const bool Expected = X >= 0 || (X == -1 && Y == -2);
                            if (Hit != Expected)
                            {
                                ++Mismatches;
                                UE_LOG(LogTemp, Warning, TEXT("CB_CORDON mismatch at %s"), *Top.ToString());
                            }
                        }
                    }
                    UE_LOG(LogTemp, Display, TEXT("CB_CORDON matched=%d/25"), 25 - Mismatches);
                }
                const bool Moved = Ash ? (Location.Y < 650 && Location.Y > 455) : Location.Y > 400;
                const bool Passed = bLookPassed && Mismatches == 0 && Grounded
                    && Moved && FMath::Abs(Location.Z) < 250;
                UE_LOG(LogTemp, Display, TEXT("CB_WALK %s location=%s grounded=%d"),
                    Passed ? TEXT("PASS") : TEXT("FAIL"), *Location.ToString(), Grounded);
                FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                    FPaths::ProjectSavedDir() / (GetWorld()->GetMapName() + TEXT("Smoke.png"))), false, false);
            }
            const bool Detail = Ash || GetWorld()->GetMapName() == TEXT("DetailCordon");
            if (Detail && !FScreenshotRequest::IsScreenshotRequested())
            {
                if (Time >= 6 && !InspectionCamera)
                {
                    InspectionCamera = GetWorld()->SpawnActor<ACameraActor>(
                        Ash ? FVector(62, 641, 121) : FVector(-210, 1150, 315),
                        Ash ? FRotator(-5, -63, 0) : FRotator(0, 132, 0));
                    if (InspectionCamera)
                    {
                        InspectionCamera->GetCameraComponent()->SetFieldOfView(Ash ? 85 : 63);
                        PC->SetViewTarget(InspectionCamera);
                    }
                }
                else if (InspectionCamera && Time >= 8 && InspectionStep == 0)
                {
                    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                        FPaths::ProjectSavedDir() / (Ash ? TEXT("Camp.png") : TEXT("Gable.png"))), false, false);
                    ++InspectionStep;
                }
                else if (InspectionCamera && Time >= 9 && InspectionStep == 1)
                {
                    InspectionCamera->SetActorLocationAndRotation(
                        Ash ? FVector(0, 535, 126) : FVector(495, 1090, 330),
                        Ash ? FRotator(0, 90, 0) : FRotator(0, 71, 0));
                    ++InspectionStep;
                }
                else if (InspectionCamera && Time >= 11 && InspectionStep == 2)
                {
                    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                        FPaths::ProjectSavedDir() / (Ash ? TEXT("AshRuin.png") : TEXT("Ruin.png"))), false, false);
                    ++InspectionStep;
                }
            }
            // После съёмки отдельно проходим каждый спуск с его верхней площадки.
            if (Ash && Time >= 12 && InspectionStep >= 3 && InspectionStep < 7)
            {
                const bool Left = InspectionStep < 5;
                const float Elapsed = Time - (Left ? 12.f : 14.5f);
                if (Elapsed >= 0 && (InspectionStep == 3 || InspectionStep == 5))
                {
                    if (InspectionCamera)
                    {
                        InspectionCamera->GetCameraComponent()->SetFieldOfView(94);
                        InspectionCamera->SetActorLocationAndRotation(
                            Left ? FVector(-2360, 1455, 147) : FVector(-322, -1225, -189),
                            Left ? FRotator(-24, 112, 0) : FRotator(-16, -86, 0));
                    }
                    GetCharacterMovement()->StopMovementImmediately();
                    SetActorLocation(Left ? FVector(-134, 30, 104) : FVector(768, -278, 100),
                        false, nullptr, ETeleportType::TeleportPhysics);
                    ++InspectionStep;
                }
                if (Elapsed >= .2f && Elapsed < 1.65f)
                    AddMovementInput(FVector(0, -1, 0));
                if (Elapsed >= 2.1f)
                {
                    const FVector P = GetActorLocation();
                    const bool Passed = P.Y < (Left ? -530 : -760) && P.Z < -110 && P.Z > -320
                        && GetCharacterMovement()->IsMovingOnGround();
                    UE_LOG(LogTemp, Display, TEXT("CB_CELLAR %s %s location=%s"),
                        Left ? TEXT("LEFT") : TEXT("RIGHT"), Passed ? TEXT("PASS") : TEXT("FAIL"), *P.ToString());
                    FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(
                        FPaths::ProjectSavedDir() / (Left ? TEXT("Refuge.png") : TEXT("RadioRoom.png"))), false, false);
                    ++InspectionStep;
                }
            }
            if (Time > (Ash ? 18 : Detail ? 13 : 8) && !FScreenshotRequest::IsScreenshotRequested())
                FPlatformMisc::RequestExit(false);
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
    const bool Outdoor = IsOutdoorMap(GetWorld());
    if (IsCampMap(GetWorld()))
    {
        RestartPlayerAtTransform(NewPlayer, FTransform(FRotator(0, -90, 0), FVector(315, 740, 65)));
        return;
    }
    RestartPlayerAtTransform(NewPlayer, FTransform(
        FRotator(0, Outdoor ? 90 : 0, 0), FVector(0, 0, Outdoor ? 120 : 10)));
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
    if (IsOutdoorMap(GetWorld()))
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
    if (!Canvas || !Mode || !Pawn || IsOutdoorMap(GetWorld())) return;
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

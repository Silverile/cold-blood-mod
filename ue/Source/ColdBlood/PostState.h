#pragma once

namespace ColdBlood
{
    enum class EPostStage { Approach, Question, Refused, Cleared, Finished };

    struct FPostState
    {
        static constexpr int GateX = 1400;
        static constexpr int TerminalY = 250;
        EPostStage Stage = EPostStage::Approach;

        static bool AtTerminal(double X, double Y)
        {
            const double DX = X - GateX;
            const double DY = Y - TerminalY;
            return X < GateX && DX * DX + DY * DY <= 250.0 * 250.0;
        }

        void Update(double X, double Y)
        {
            if (Stage == EPostStage::Cleared && X > GateX + 200)
                Stage = EPostStage::Finished;
            else if ((Stage == EPostStage::Question || Stage == EPostStage::Refused) && !AtTerminal(X, Y))
                Stage = EPostStage::Approach;
        }

        void Use(double X, double Y)
        {
            if (AtTerminal(X, Y) && (Stage == EPostStage::Approach || Stage == EPostStage::Refused))
                Stage = EPostStage::Question;
        }

        void Answer(bool Correct)
        {
            if (Stage == EPostStage::Question)
                Stage = Correct ? EPostStage::Cleared : EPostStage::Refused;
        }
    };
}

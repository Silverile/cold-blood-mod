#include "../Source/ColdBlood/PostState.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace ColdBlood;
    FPostState Post;
    Post.Use(0, 0);
    Post.Answer(true);
    assert(Post.Stage == EPostStage::Approach);
    assert(!Post.AtTerminal(1450, 250));
    Post.Use(1250, 250);
    assert(Post.Stage == EPostStage::Question);
    Post.Update(800, 250);
    Post.Answer(true);
    assert(Post.Stage == EPostStage::Approach);
    Post.Use(1250, 250);
    Post.Answer(false);
    assert(Post.Stage == EPostStage::Refused);
    Post.Answer(true);
    assert(Post.Stage == EPostStage::Refused);
    Post.Use(1250, 250);
    Post.Answer(true);
    assert(Post.Stage == EPostStage::Cleared);
    Post.Update(1450, 0);
    assert(Post.Stage == EPostStage::Cleared);
    Post.Update(1800, 0);
    Post.Use(1250, 250);
    Post.Answer(false);
    assert(Post.Stage == EPostStage::Finished);
    puts("OK: distance, cancel, refusal, retry, clearance, crossing, terminal state");
}

#if WITH_DEV_AUTOMATION_TESTS && WITH_EDITOR

#include "VoxEntranceBasis.h"
#include "Misc/AutomationTest.h"
#include <limits>

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FVoxEntranceBasisTest, "VoxShow.Ingresso.BasiTangenti",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)

bool FVoxEntranceBasisTest::RunTest(const FString& Parameters)
{
	using VoxEntranceBasis::Repair;
	const FVector3f X(1,0,0), Y(0,1,0), Z(0,0,1);
	const FVector2f U(1,0), V(0,1), Collapsed(0,0);
	FVector3f T = Y;
	float S = -1.f;
	TestFalse(TEXT("Base Mikk invariata"), Repair(Z,X,Y,U,V,T,S));
	TestTrue(TEXT("Tangente e segno originali"), T == Y && S == -1.f);

	T = FVector3f::ZeroVector;
	TestTrue(TEXT("Tangente assente"), Repair(Z,X,Y,U,V,T,S));
	TestTrue(TEXT("Base diretta"), T == X && S == 1.f);
	TestFalse(TEXT("Seconda lettura stabile"), Repair(Z,X,Y,U,V,T,S));

	T = Z;
	TestTrue(TEXT("Tangente parallela alla normale"), Repair(Z,X,Y,-U,V,T,S));
	TestTrue(TEXT("UV specchiate"), T == -X && S == -1.f && (Z ^ T) * S == Y);

	T = -Z;
	TestTrue(TEXT("Piccole coordinate e ordine invertito"),
		Repair(Z,Y*1.e-10f,X*1.e-10f,V*1.e-10f,U*1.e-10f,T,S));
	TestTrue(TEXT("Stessa direzione di U"), T.Equals(X,1.e-5f) && S == 1.f);

	S = std::numeric_limits<float>::quiet_NaN();
	TestTrue(TEXT("Segno non finito"), Repair(Z,X,Y,U,-V,T,S));
	TestTrue(TEXT("Orientamento ricostruito con V"), T.Equals(X,1.e-5f) && S == -1.f);

	T.X = std::numeric_limits<float>::infinity();
	TestTrue(TEXT("UV coincidenti"), Repair(Z,X+Z,3.f*X,Collapsed,Collapsed,T,S));
	TestTrue(TEXT("Lato proiettato e segno mantenuto"), T == X && S == -1.f);

	const FVector3f N = FVector3f(2,1,-2).GetSafeNormal();
	T = N;
	S = 0.f;
	TestTrue(TEXT("Nessuna direzione utilizzabile"), Repair(N,N,N,Collapsed,Collapsed,T,S));
	TestTrue(TEXT("Base di riserva ortonormale"), T.IsNormalized() && (N ^ T).IsNormalized()
		&& FMath::Abs(N | T) < 1.e-5f && S == 1.f);
	TestFalse(TEXT("Nessuna ulteriore modifica"), Repair(N,N,N,Collapsed,Collapsed,T,S));
	return true;
}

#endif

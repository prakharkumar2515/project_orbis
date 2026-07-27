import asyncio
from dependencies import get_auth_registry, get_auth_service
from schema.auth import LoginRequest
from routers.auth import login


async def test_flow():
    print("Testing Registry directly...")
    registry = get_auth_registry()
    res1 = await registry.validate_credentials("admin", "admin")
    print("Valid credentials result:", res1)
    res2 = await registry.validate_credentials("admin", "wrong")
    print("Invalid credentials result:", res2)

    print("\nTesting Service directly...")
    service = get_auth_service(registry)
    session1 = await service.login("admin", "admin")
    print("Valid service result:", session1)
    session2 = await service.login("admin", "wrong")
    print("Invalid service result:", session2)

    print("\nTesting API router handler directly...")
    request = LoginRequest(username="admin", password="admin")
    response = await login(request, service)
    print("Router response:", response)


if __name__ == "__main__":
    asyncio.run(test_flow())

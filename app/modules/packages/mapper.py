from app.modules.packages.model import Package
from app.modules.packages.schema import PackageCreate, PackageResponse, PackageUpdate


def package_create_to_model(data: PackageCreate) -> Package:
    return Package(**data.model_dump())


def package_to_response(package: Package) -> PackageResponse:
    return PackageResponse.model_validate(package)


def update_package_model(package: Package, data: PackageUpdate) -> Package:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(package, field, value)

    return package

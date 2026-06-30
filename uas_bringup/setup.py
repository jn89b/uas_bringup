from glob import glob
from setuptools import find_packages, setup

package_name = "uas_bringup"

setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["tests", "tests.*"]),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
        (f"share/{package_name}", ["package.xml"]),
        (f"share/{package_name}/launch", glob("launch/*.launch.py")),
        (f"share/{package_name}/config/sitl", glob("config/sitl/*.yaml")),
        (f"share/{package_name}/config/hardware", glob("config/hardware/*.yaml")),
        (f"share/{package_name}/docs", glob("docs/*.md")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="UAS Autonomy Team",
    maintainer_email="maintainer@example.com",
    description="Staged launch profiles and readiness tooling for the UAS autonomy stack.",
    license="Apache-2.0",
    entry_points={
        "console_scripts": [
            "stack_readiness = uas_bringup.stack_readiness:main",
        ],
    },
)

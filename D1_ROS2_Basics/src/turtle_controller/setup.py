from setuptools import find_packages, setup


package_name = "turtle_controller"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="sanshui",
    maintainer_email="sanshui@todo.todo",
    description="Closed-loop controller for ROS 2 turtlesim",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "controller = turtle_controller.controller:main",
        ],
    },
)

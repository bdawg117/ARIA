from setuptools import find_packages, setup

package_name = 'aria_ai'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name, ['aria_ai/aria_prompt.txt']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='krawlingkorpse',
    maintainer_email='brimandev@gmail.com',
    description="ARIA's AI brain node — handles LLM inference and ROS2 command dispatch",
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'aria = aria_ai.aria:main',
            'aria_tts = aria_ai.aria_tts:main',
            'aria_ears = aria_ai.aria_ears:main',
            'aria_terminal = aria_ai.aria_terminal:main',
        ],
    },
)

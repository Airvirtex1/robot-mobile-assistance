from glob import glob
from setuptools import setup

package_name = 'robot_slam'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Matéo Repulles',
    description='Cartographie (SLAM) du robot réel.',
    license='MIT',
    entry_points={'console_scripts': ['scan_fixe = robot_slam.scan_fixe:main']},
)

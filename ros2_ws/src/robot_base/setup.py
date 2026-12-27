from glob import glob
from setuptools import setup

package_name = 'robot_base'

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
    description='Base mobile : bringup et chien de garde.',
    license='MIT',
    entry_points={'console_scripts': [
        'cmd_vel_watchdog = robot_base.cmd_vel_watchdog:main',
        'teleop_zqsd = robot_base.teleop_zqsd:main',
        'scan_filtre = robot_base.scan_filtre:main',
        'contour_secu = robot_base.contour_secu:main',
    ]},
)

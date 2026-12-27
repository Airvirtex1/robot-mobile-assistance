from glob import glob
from setuptools import setup

package_name = 'robot_nav'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.py')),
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        ('share/' + package_name + '/worlds', glob('worlds/*.world')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Matéo Repulles',
    description='Navigation Nav2 : paramètres du robot, lancement en simulation, test.',
    license='MIT',
    entry_points={'console_scripts': [
        'test_nav_sim = robot_nav.test_nav_sim:main',
        'test_securite_sim = robot_nav.test_securite_sim:main',
        'carte_vers_monde = robot_nav.carte_vers_monde:main',
        'zones_vers_masque = robot_nav.zones_vers_masque:main',
    ]},
)

from setuptools import setup

package_name = 'ay_yildiz_project'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sena',
    maintainer_email='sena@todo.todo',
    description='Ay Yildiz ROS2 Project',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
       'hilal = ay_yildiz_project.hilal_node:main',
       'star = ay_yildiz_project.star_node:main', ],
    },
)
